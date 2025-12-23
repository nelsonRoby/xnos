FROM python:3.11
# docker build v2.9
ARG user=yfapp
RUN sed -i -e 's/^APT/# APT/' -e 's/^DPkg/# DPkg/' /etc/apt/apt.conf.d/docker-clean
RUN sed -i 's#http://deb.debian.org/debian#https://mirrors.ustc.edu.cn/debian#g' /etc/apt/sources.list.d/debian.sources
RUN apt-get update && apt-get -y install rsync sshpass supervisor
RUN useradd --create-home --no-log-init --shell /bin/bash ${user} && adduser ${user} sudo && echo "${user}:1"|chpasswd
RUN usermod -u 1000 ${user} && usermod -G 1000 ${user} && mkdir /home/${user}/ynos
WORKDIR /home/${user}/ynos
COPY pip.conf /root/.pip/
COPY requirements.txt /home/${user}/ynos
COPY ynos.conf /etc/supervisor/conf.d/
RUN pip install --no-cache-dir -r /home/${user}/ynos/requirements.txt && \
    echo "StrictHostKeyChecking no" >> /etc/ssh/ssh_config && echo 'Asia/Shanghai' > /etc/timezone && \
    sed -i '/\[supervisord\]/a nodaemon\=true' /etc/supervisor/supervisord.conf && \
    rm -rf /home/${user}/ynos
COPY . /home/${user}/ynos
ENV PYTHONOPTIMIZE 1
ENV LANG C.UTF-8pwd
ENV TZ='Asia/Shanghai'
#RUN celery worker -A ynos -c 4 -l info
ENTRYPOINT ["/usr/bin/supervisord","-c", "/etc/supervisor/supervisord.conf"]