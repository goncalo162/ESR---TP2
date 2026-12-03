# Vista de consola. As linhas não reconhecidas, incluindo erros, passam intactas.
function field(line, key,    value) {
    if (!match(line, "(^|[ [,])" key "="))
        return ""
    value = substr(line, RSTART + RLENGTH)
    sub(/[^[:alnum:]_-].*$/, "", value)
    return value
}

# Mensagens de manutenção frequentes, com o prefixo real do observador OTT.
/^EVENT node=[^ ]+ instance=[^ ]+ Received\[/ {
    message = index($0, ", message=ControlMessage[")
    if (message && substr($0, message) ~ /^, message=ControlMessage\[version=[0-9]+, type=(PROBE_PING|PROBE_PONG|STREAM_ANNOUNCE|SUBSCRIPTION_RENEW),/)
        next
}

/^EVENT node=[^ ]+ instance=[^ ]+ Neighbor(Up|Down)\[/ {
    node = field($0, "node")
    peer = field($0, "nodeId")
    connection = field($0, "connectionId")
    down = $0 ~ / NeighborDown\[/
    reason = field($0, "reason")
    if (node != "" && peer != "" && connection != "" && (!down || reason != "")) {
        printf "%s node=%s peer=%s connectionId=%s%s\n", \
            (down ? "DOWN" : "UP"), node, peer, connection, (down ? " reason=" reason : "")
        fflush()
        next
    }
}

{ print; fflush() }
