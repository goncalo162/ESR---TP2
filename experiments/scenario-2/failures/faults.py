"""Inject one fault confined to an owned scenario-2 session."""
from ipaddress import ip_address
import json
import os
import re
import signal
import uuid

# Link sides in the canonical cenario2.xml.
LINKS = {'R2': ('eth1', 'eth1'), 'R3': ('eth2', 'eth1')}
ESTABLISHED = ('ss', '-Htnp', 'state', 'established')


def ipv4_endpoint(token):
    host, port = token.rsplit(':', 1)
    address = ip_address(host.removeprefix('[').removesuffix(']'))
    if address.version == 6:
        address = address.ipv4_mapped
    if address is None or not port.isdecimal() or not 1 <= int(port) <= 65535:
        raise ValueError('Expected an IPv4 socket endpoint with a numeric port')
    return str(address), port


def owned_sockets(rows, pid):
    owner = re.compile(r'\bpid=' + str(pid) + r'\b')
    sockets = []
    for row in rows.splitlines():
        columns = row.split(maxsplit=4)
        if len(columns) != 5 or not owner.search(columns[4]):
            continue
        try:
            local = ipv4_endpoint(columns[2])
            remote = ipv4_endpoint(columns[3])
        except ValueError:
            continue
        sockets.append((*local, *remote))
    return sockets


class Fault:
    def __init__(self, run, case, parent):
        self.run = run
        self.case = case
        self.parent = parent
        self.table = 'v026a_' + uuid.uuid4().hex[:12]
        self.firewall_node = None
        self.link_sides = []
        self.killed = None

    def firewall(self, node, rules):
        table = self.table
        lines = [f'add table inet {table}']
        for chain, rows in rules.items():
            lines.append(f'add chain inet {table} {chain} {{ type filter hook {chain} priority 0; policy accept; }}')
            lines.extend(f'add rule inet {table} {chain} {rule} counter drop' for rule in rows)
        script = '\n'.join(lines) + '\n'
        self.run.command(node, 'nft', '-c', '-f', '-', data=script)
        self.firewall_node = node
        self.run.command(node, 'nft', '-f', '-', data=script)
        (self.run.output / 'fault-rules.nft').write_text(script)

    def cut_tcp(self):
        r, parent = self.run, self.parent
        addresses = r.peer_addresses(parent)
        client_ip, client_port = r.nodes['C1']['host'], r.nodes['C1']['control']
        parent_port = r.nodes[parent]['control']
        alternate = 'R3' if parent == 'R2' else 'R2'
        alternate_ips = r.peer_addresses(alternate)
        alternate_port = r.nodes[alternate]['control']
        pid = r.processes['C1'].pid
        before = owned_sockets(r.command('C1', *ESTABLISHED), pid)
        matching = [(local, sport, remote, dport) for local, sport, remote, dport in before
                    if local == client_ip and remote in addresses
                    and (int(sport) == client_port or int(dport) == parent_port)]
        r.require(len(matching) == 1, 'Expected one established C1-to-parent socket')
        local, sport, remote, dport = matching[0]
        survivors = [(ip, src, peer, dst) for ip, src, peer, dst in before
                     if ip == client_ip and peer in alternate_ips
                     and (int(src) == client_port or int(dst) == alternate_port)]
        r.require(len(survivors) == 1, 'Expected one established C1-to-alternate socket')
        evidence = {'pid': pid, 'target': matching[0], 'alternate': survivors[0]}
        r.data['tcp_cut'] = evidence
        match = ('src', local, 'sport', '=', ':' + sport, 'dst', remote, 'dport', '=', ':' + dport)
        filtered = r.command('C1', *ESTABLISHED, *match)
        r.require(len(filtered.splitlines()) == 1 and owned_sockets(filtered, pid) == matching,
                  'TCP destroy filter did not match exactly the owned target socket')
        evidence['target_filter_verified'] = True
        peers = '{ ' + ', '.join(addresses) + ' }'
        self.firewall('C1', {
            'input': [f'ip saddr {peers} tcp sport {parent_port}', f'ip saddr {peers} tcp dport {client_port}'],
            'output': [f'ip daddr {peers} tcp sport {client_port}', f'ip daddr {peers} tcp dport {parent_port}'],
        })
        r.command('C1', 'ss', '-K', *match)
        evidence['destroy_requested'] = True
        remaining = r.command('C1', *ESTABLISHED, *match)
        after = owned_sockets(r.command('C1', *ESTABLISHED), pid)
        evidence['target_absent'] = not remaining.strip() and matching[0] not in after
        evidence['alternate_preserved'] = after.count(survivors[0]) == 1
        r.require(evidence['target_absent'], 'The established control socket survived the cut')
        r.require(evidence['alternate_preserved'], 'The alternate control socket was lost during the cut')

    def apply(self):
        r, parent, case = self.run, self.parent, self.case
        if case == 'A1':
            process = r.processes[parent]
            r.require(process.pid and process.start_ticks and process._ticks(process.pid) == process.start_ticks,
                      'Relay PID/start-time not verified')
            os.kill(process.pid, signal.SIGKILL)
            self.killed = parent
            process.proc.wait(timeout=5)
            r.require(process._ticks(process.pid) is None, 'Relay JVM still exists')
            r.command('C1', 'ping', '-n', '-I', r.nodes['C1']['host'], '-c', '1', '-W', '1', r.nodes[parent]['host'])
            alternate = 'R3' if parent == 'R2' else 'R2'
            r.require(r.processes[alternate].proc.poll() is None, 'Alternate relay JVM stopped during fault')
        elif case == 'A2':
            self.cut_tcp()
        elif case == 'A3':
            all_peers = sorted({ip for node in r.nodes if node != 'C1' for ip in r.peer_addresses(node)})
            peers = '{ ' + ', '.join(all_peers) + ' }'
            self.firewall('C1', {'input': [f'ip saddr {peers} meta l4proto {{ tcp, udp }}'],
                                 'output': [f'ip daddr {peers} meta l4proto {{ tcp, udp }}']})
        elif case == 'A4':
            upstream, client = r.nodes[parent], r.nodes['C1']
            self.firewall(parent, {'output': [f"ip saddr {upstream['host']} ip daddr {client['host']}"
                                              f" udp sport {upstream['data']} udp dport {client['data']}"]})
        elif case == 'A5':
            interfaces = [('R1', LINKS[parent][0]), (parent, LINKS[parent][1])]
            for node, device in interfaces:
                state = json.loads(r.command(node, 'ip', '-j', 'link', 'show', 'dev', device))
                r.require(len(state) == 1 and 'UP' in state[0]['flags'], 'Expected active physical interface')
            for node, device in interfaces:
                self.link_sides.append((node, device))
                r.command(node, 'ip', 'link', 'set', 'dev', device, 'down')
        elif case == 'A6':
            r.query('C1', 'stop', lambda rows: any(line == 'STOP requested=true' for _, line in rows))

    def restore(self, restart):
        r = self.run
        if self.firewall_node:
            node = self.firewall_node
            try:
                tables = json.loads(r.command(node, 'nft', '-j', 'list', 'tables'))
                if any(row.get('table', {}).get('name') == self.table for row in tables['nftables']):
                    state = json.loads(r.command(node, 'nft', '-j', 'list', 'table', 'inet', self.table))
                    (r.output / 'fault-counters.json').write_text(json.dumps(state, indent=2) + '\n')
                    r.data['fault_drops'] = sum(expression.get('counter', {}).get('packets', 0)
                                                for entry in state['nftables']
                                                for expression in entry.get('rule', {}).get('expr', []))
            finally:
                r.command(node, 'nft', 'delete', 'table', 'inet', self.table, allowed=(0, 1))
            remaining = json.loads(r.command(node, 'nft', '-j', 'list', 'tables'))
            r.require(not any(row.get('table', {}).get('name') == self.table for row in remaining['nftables']),
                      'Owned firewall table survived restoration')
            self.firewall_node = None
        while self.link_sides:
            node, device = self.link_sides[-1]
            r.command(node, 'ip', 'link', 'set', 'dev', device, 'up')
            state = json.loads(r.command(node, 'ip', '-j', 'link', 'show', 'dev', device))
            r.require(len(state) == 1 and 'UP' in state[0]['flags'], 'Physical interface restoration not verified')
            self.link_sides.pop()
        if self.killed and restart:
            previous = r.processes.pop(self.killed)
            state = previous.finish()
            r.data['intentionally_killed_relay'] = state
            r.require(state['pid_gone'] and state['reader_terminated']
                      and state['wrapper_exit'] == state['java_exit'] == 137, 'Expected SIGKILL exit evidence')
            r.start_node(self.killed, suffix='-return')
            self.killed = None
