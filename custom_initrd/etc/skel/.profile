export PATH=$HOME/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
[ -d /etc/sysconfig/tcedir/ondemand ] && export PATH=$PATH:/etc/sysconfig/tcedir/ondemand
export PS1=''
if [ ! -f /tmp/.X_started ]; then
    touch /tmp/.X_started
    echo "Starting X" > /dev/ttyS0
    sudo touch /tmp/splash_done 2>/dev/null
    sudo pkill -9 tiny_splash 2>/dev/null || true
    startx > /dev/ttyS0 2>&1
fi
