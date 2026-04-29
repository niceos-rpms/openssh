%define privsep_path  %{_datadir}/empty.sshd
%global sshd_services sshd.service sshd-keygen.service
%global _unitdir      %{_prefix}/lib/systemd/system

Name:           openssh
Version:        9.9p2
Release:        3%{?dist}
Summary:        Open source toolkit for secure remote authentication and data transfer
Summary(ru):    Открытый набор инструментов для безопасной удаленной аутентификации и передачи данных
License:        BSD
URL:            https://www.openssh.com
Source0:        https://ftp.openbsd.org/pub/OpenBSD/OpenSSH/portable/%{name}-%{version}.tar.gz

# RU: Системные юниты и конфигурационные файлы.
# EN: Systemd units and configuration files.
Source1:        sshd.socket
Source2:        sshd.service
Source3:        sshd-keygen.service
Source4:        sshdat.service
Source5:        %{name}.sysusers.conf
Source6:        50-niceos.conf

Patch1001: openssh-9.9p2-CVE-2026-35385-scp-clear-setid-bits.patch
Patch1002: openssh-9.9p2-CVE-2026-35414-principals-comma-matching.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  Linux-PAM-devel
BuildRequires:  e2fsprogs-devel
BuildRequires:  groff
BuildRequires:  libedit-devel
BuildRequires:  openssl-devel
%if %{with bootstrap}
BuildRequires:  krb5-devel
BuildRequires:  systemd-devel
%endif

Requires:       Linux-PAM
Requires:       openssl
Requires:       systemd
Requires(pre):  systemd-rpm-macros
Requires:       %{name}-clients = %{version}-%{release}
Requires:       %{name}-server = %{version}-%{release}

%description
OpenSSH is a suite of tools for secure remote access to networked systems. It
includes the ssh client and sshd server, as well as scp and sftp for secure
file transfer. OpenSSH provides encrypted connections and strong user
authentication.

%description -l ru
OpenSSH — набор утилит для безопасного удаленного доступа к сетевым ресурсам.
Включает ssh (клиент), sshd (сервер), scp (копирование файлов) и sftp
(безопасный файловый трансфер). Обеспечивает шифрование соединений и
аутентификацию пользователей.

%package        clients
Summary:        OpenSSH clients for remote access and file transfer
Summary(ru):    Клиенты OpenSSH для удалённого доступа и передачи файлов
Requires:       zlib

%description -n %{name}-clients
Client-side applications for secure remote access. Includes ssh, scp and sftp
for authentication and data transfer over the network.

%description -l ru -n %{name}-clients
Клиентские приложения для безопасного удаленного доступа к системам. Включает
ssh, scp и sftp для аутентификации и передачи данных по сети.

%package        server
Summary:        OpenSSH server providing the sshd daemon
Summary(ru):    Серверная часть OpenSSH, предоставляющая демон sshd
Requires:       Linux-PAM
Requires:       e2fsprogs-libs
Requires:       ncurses-terminfo
Requires:       shadow
Requires:       %{name}-clients = %{version}-%{release}
Requires(post): /usr/bin/chown
Requires(pre):  /usr/sbin/groupadd
Requires(pre):  /usr/sbin/useradd

%description -n %{name}-server
The OpenSSH server component providing the sshd daemon for secure remote
logins and remote command execution.

%description -l ru -n %{name}-server
Серверная часть OpenSSH, обеспечивающая безопасный удаленный доступ к системам
через сеть. Позволяет администраторам и пользователям подключаться к серверам
для управления и выполнения задач.

%package        socket
Summary:        Systemd socket units for OpenSSH server
Summary(ru):    Systemd-сокеты для серверной части OpenSSH
Requires:       %{name}-server = %{version}-%{release}

%description -n %{name}-socket
This subpackage provides systemd socket/service units for OpenSSH server
socket activation and related connection management.

%description -l ru -n %{name}-socket
Подпакет содержит systemd socket/service-юниты для сокет-активации OpenSSH и
связанного управления соединениями.

%prep
%autosetup -p1

%build
sh ./configure --host=%{_host} --build=%{_build} \
    CFLAGS="%{optflags}" \
    CXXFLAGS="%{optflags}" \
    --program-prefix= \
    --prefix=%{_prefix} \
    --exec-prefix=%{_prefix} \
    --bindir=%{_bindir} \
    --sbindir=%{_sbindir} \
    --sysconfdir=%{_sysconfdir}/ssh \
    --datadir=%{_datadir}/sshd \
    --includedir=%{_includedir} \
    --libdir=%{_libdir} \
    --libexecdir=%{_libexecdir} \
    --localstatedir=%{_localstatedir} \
    --sharedstatedir=%{_sharedstatedir} \
    --mandir=%{_mandir} \
    --infodir=%{_infodir} \
    --with-privsep-path=%{privsep_path} \
    --with-pam \
    --enable-strip=no \
    --with-kerberos5=%{_prefix} \
    --with-sandbox=seccomp_filter

%make_build

%install
%make_install %{?_smp_mflags}
install -vdm755 %{buildroot}%{privsep_path}

mkdir -p %{buildroot}%{_unitdir}
install -m644 %{SOURCE1} %{buildroot}%{_unitdir}/sshd.socket
install -m644 %{SOURCE2} %{buildroot}%{_unitdir}/sshd.service
install -m644 %{SOURCE3} %{buildroot}%{_unitdir}/sshd-keygen.service
install -m644 %{SOURCE4} %{buildroot}%{_unitdir}/sshd@.service

install -m755 contrib/ssh-copy-id %{buildroot}%{_bindir}/
install -m644 contrib/ssh-copy-id.1 %{buildroot}%{_mandir}/man1/

install -p -D -m 0644 %{SOURCE5} %{buildroot}%{_sysusersdir}/%{name}.sysusers.conf

# NiceOS sshd drop-in policy
install -d -m 0755 %{buildroot}%{_sysconfdir}/ssh/sshd_config.d
install -m 0644 %{SOURCE6} %{buildroot}%{_sysconfdir}/ssh/sshd_config.d/50-niceos.conf

# Ensure sshd_config includes drop-in directory on fresh installs
# (This affects only the packaged file in buildroot; user file on upgrade is handled in %post below.)
if [ -f %{buildroot}%{_sysconfdir}/ssh/sshd_config ]; then
    if ! grep -Eq '^[[:space:]]*Include[[:space:]]+/etc/ssh/sshd_config\.d/\*\.conf([[:space:]]+.*)?$' \
        %{buildroot}%{_sysconfdir}/ssh/sshd_config; then
        printf '\n# NiceOS: enable drop-in configs\nInclude /etc/ssh/sshd_config.d/*.conf\n' \
          >> %{buildroot}%{_sysconfdir}/ssh/sshd_config
    fi
fi

%preun server
%systemd_preun %{sshd_services}

%post server
# Каталог для drop-in конфигов (на всякий случай; в свежей установке он уже будет из %files)
install -d -m 0755 /etc/ssh/sshd_config.d >/dev/null 2>&1 || :

# ВАЖНО: %config(noreplace) на апдейте не заменит /etc/ssh/sshd_config, поэтому Include
# может не появиться автоматически. Делаем только одну безопасную миграцию:
# добавляем строку Include, если ее еще нет.
if [ -f /etc/ssh/sshd_config ]; then
    if ! grep -Eq '^[[:space:]]*Include[[:space:]]+/etc/ssh/sshd_config\.d/\*\.conf([[:space:]]+.*)?$' /etc/ssh/sshd_config; then
        printf '\n# NiceOS: enable drop-in configs\nInclude /etc/ssh/sshd_config.d/*.conf\n' >> /etc/ssh/sshd_config
    fi
fi

%systemd_post %{sshd_services}


%postun server
%systemd_postun_with_restart %{sshd_services}

%files
%defattr(-,root,root,-)

%files -n %{name}-server
%defattr(-,root,root,-)
%dir %attr(0755,root,root) %{_sysconfdir}/ssh/sshd_config.d
%attr(0644,root,root) %{_sysconfdir}/ssh/sshd_config.d/50-niceos.conf
%dir %attr(0711,root,root) %{privsep_path}
%attr(0644,root,root) %config(noreplace) %{_sysconfdir}/ssh/sshd_config
%{_unitdir}/sshd-keygen.service
%{_unitdir}/sshd.service
%{_sbindir}/sshd
%{_libexecdir}/sftp-server
%{_libexecdir}/sshd-session
%{_mandir}/man5/sshd_config.5.gz
%{_mandir}/man8/sshd.8.gz
%{_mandir}/man5/moduli.5.gz
%{_mandir}/man8/sftp-server.8.gz
%{_sysusersdir}/%{name}.sysusers.conf

%files -n %{name}-clients
%defattr(-,root,root,-)
%dir %attr(0755,root,root) %{_sysconfdir}/ssh
%attr(0644,root,root) %config(noreplace) %{_sysconfdir}/ssh/moduli
%attr(0644,root,root) %config(noreplace) %{_sysconfdir}/ssh/ssh_config
%{_bindir}/scp
%{_bindir}/sftp
%{_bindir}/ssh
%{_bindir}/ssh-add
%{_bindir}/ssh-agent
%{_bindir}/ssh-copy-id
%{_bindir}/ssh-keygen
%{_bindir}/ssh-keyscan
%{_libexecdir}/ssh-keysign
%{_libexecdir}/ssh-pkcs11-helper
%{_libexecdir}/ssh-sk-helper
%{_mandir}/man1/scp.1.gz
%{_mandir}/man1/sftp.1.gz
%{_mandir}/man1/ssh.1.gz
%{_mandir}/man1/ssh-add.1.gz
%{_mandir}/man1/ssh-agent.1.gz
%{_mandir}/man1/ssh-copy-id.1.gz
%{_mandir}/man1/ssh-keygen.1.gz
%{_mandir}/man1/ssh-keyscan.1.gz
%{_mandir}/man5/ssh_config.5.gz
%{_mandir}/man8/ssh-keysign.8.gz
%{_mandir}/man8/ssh-pkcs11-helper.8.gz
%{_mandir}/man8/ssh-sk-helper.8.gz

%files -n %{name}-socket
%defattr(-,root,root,-)
%{_unitdir}/sshd.socket
%{_unitdir}/sshd@.service

%changelog
* Thu Apr 30 2026 Stanislav Belikov <niceos@ncsgp.ru> - 9.9p2-3
- Backport upstream scp setuid/setgid clearing fix for CVE-2026-35385.
- Backport upstream authorized_keys principals matching fix for CVE-2026-35414.
- Triage CVE-2026-35386 as already fixed/not affected in NiceOS 9.9p2 code path:
  command-line remote usernames are validated before use.
- Keep OpenSSH on the NiceOS 5.2 pinned 9.9p2 line; do not update to 10.3.
* Mon Feb 16 2026 NiceOS Team <niceos@ncsgp.ru> - 9.9p2-2
- Added Include /etc/ssh/sshd_config.d/*.conf
* Fri Jan 09 2026 NiceOS Team <niceos@ncsgp.ru> - 9.9p2-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
