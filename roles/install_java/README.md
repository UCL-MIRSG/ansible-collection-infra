# Ansible Role: mirsg.infrastructure.install_java

A role to install and configure Java using
[Adoptium's Eclipse Temurin](https://adoptium.net/).

## Role Variables

`java_profile_d`: Defaults to "/etc/profile.d".

`java_major_version`: The major version of Java to install. **Required**: no
default, so callers must set it explicitly.

`java_package`: The Eclipse Temurin package name, derived from
`java_major_version` (e.g. `temurin-8-jdk`).

`java_home`: The JDK's install directory. Defaults to `/usr/lib/jvm/jre`.

`java_adoptium_repo_baseurl` / `java_adoptium_repo_gpgkey`: The Temurin yum
repository and GPG key used to install the package.

`java_download_retries` / `java_download_delay`: How many times to retry a
failed download from the Adoptium repository, and the seconds between tries.
Default to `4` and `15`.

`java_minimum_versions`: The oldest acceptable build of each Java major version,
as the package's version. Defaults to `{"21": "21.0.13.1"}` (fixes
CVE-2026-114938, "Java4Shell"). The package is otherwise installed once and
never upgraded, so when the installed build is older than this the role upgrades
it to the latest build in the repository, and fails if that is still too old
(for example a stale mirror).

`java_minimum_version`: The minimum for `java_major_version`, looked up in
`java_minimum_versions`. Set it to `""` to accept any build.

When the role upgrades the package it sets the fact `java_package_upgraded`.
Services already running keep using the old build until they restart: the
`tomcat` role restarts Tomcat when this fact is true; other services must be
restarted by their own roles or by hand.

## Example Playbook

```yaml
- hosts: servers
  roles:
    - role: mirsg.infrastructure.install_java
      vars:
        java_major_version: 21
```
