n=0
for t in tests/*.sh; do sh $t || n=$((n+1)); done
echo failed: $n
echo ran: 1
