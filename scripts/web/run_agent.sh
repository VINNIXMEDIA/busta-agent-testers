#!/usr/bin/env bash
# Network probe (throwaway branch): does our own server answer this GitHub machine? No browser, no model, no app data.
IP=$(curl -s -m 10 https://api.ipify.org); IP2=$(curl -s -m 10 https://ifconfig.me/ip)
for i in 1 2 3 4; do
  for u in https://bostaapp.com/ https://api.bostaapp.com/api/health; do
    echo "NETLAB ip=$IP/$IP2 try=$i $u $(curl -s -o /dev/null -m 20 -w 'code=%{http_code} connect=%{time_connect} total=%{time_total} err=%{exitcode}' "$u")"
  done
  sleep 15
done
echo "NETLAB ip=$IP control github=$(curl -s -o /dev/null -m 20 -w '%{http_code}' https://github.com/)"
exit 0
