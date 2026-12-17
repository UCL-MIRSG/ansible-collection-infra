# Ansible Role: mirsg.infrastructure.postgresql

This role will install and configure a PostgreSQL database on a server.

This role is tested on the following operating systems:

- CentOS 7
- Rocky Linux 9

## PostgreSQL version

`postgresql_version` defaults to `16`, or `14` on EL7, where PostgreSQL 16 was
never built. PostgreSQL 14 reached end of life in November 2026 and is no longer
in the PGDG repositories for EL8 and later. To move an existing database to a
new version, use the [postgresql_upgrade role](../postgresql_upgrade/README.md),
or set `postgresql_version` to the installed version to keep it.

The role fails before changing anything if a PostgreSQL service for another
version is enabled or running, because installing a new version next to it would
start an empty database. Set `postgresql_allow_other_versions: true` to run two
versions on purpose, on different ports.

## Role Variables

There are several **optional** variables for the PostgreSQL server. See the
[defaults here](defaults/main.yml).

There are also several **required** variables you will need to set before using
this role.

### Variables required by both the server and client

| Name                                 | Description                                                                         |
| ------------------------------------ | ----------------------------------------------------------------------------------- |
| `postgresql_rpm_gpg_key_pgdg_x86_64` | URL from which to download the RPM GPP key for Intel chips; not needed for CentOS 7 |
| `postgresql_rpm_gpg_key_pgdg_x86_64` | URL from which to download the RPM GPP key for ARM chips; not needed for CentOS 7   |
| `postgresql_use_ssl`                 | Whether to use SSL                                                                  |

### Required variables for the PostgreSQL server

| Name                                                | Description                                                                                                  |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `postgresql_database.database_name`                 | Name of the database to create                                                                               |
| `postgresql_database.user_name`                     | User for the database                                                                                        |
| `postgresql_database.user_password`                 | Password for the database (this should be stored in an Ansible Vault)                                        |
| `postgresql_connection.host`                        | Hostname of the server                                                                                       |
| `postgresql_connection.port`                        | Port that PostgreSQL is exposed on (should be 5432)                                                          |
| `postgresql_connection.client_ip`                   | IP address from which to allow incoming connections                                                          |
| `postgresql_connection.client_certificate_filename` | Where to copy the client certificate to on the server; only required if using `postgresql_use_ssl` is `true` |
| `postgresql_connection.listen_address`              | IP address(es) the server should listen on                                                                   |
| `postgresql_connection.subnet_mask`                 | Subnet mask to apply to `postgresql_connection.client_ip` for incoming connections                           |

Note, if `postgresql_use_ssl` is set to `true`, you will also need to define a
`postgresql_ssl_certificate` variable. for generating the server certificate.
Generation of new certificates can be disabled by setting
`postgresql_generate_certs` to `false` (defaults to `true`).

See the
[`mirsg.infrastructure.ssl_certificates` README](../ssl_certificates/README.md)
for a description of how to define this variable.

### Multiple databases and other optional settings

These variables have defaults that keep the behaviour described above.

| Name                                     | Default                 | Description                                                                                                                                                                                                                     |
| ---------------------------------------- | ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `postgresql_databases`                   | `[postgresql_database]` | Databases to create; replaces `postgresql_database` (see below)                                                                                                                                                                 |
| `postgresql_auth_method`                 | `md5`                   | `pg_hba.conf` authentication method for client connections, e.g. `scram-sha-256`                                                                                                                                                |
| `postgresql_ssl_verify_client`           | `true`                  | When using SSL, require a client certificate (`clientcert=verify-ca`) and copy it from the cache to the server                                                                                                                  |
| `postgresql_extra_config`                | `{}`                    | Server settings written to `conf.d/postgresql_extra.conf`, which override those in `postgresql.conf`                                                                                                                            |
| `postgresql_configure_backup`            | `true`                  | Configure the nightly cron backup of every database in `postgresql_databases`                                                                                                                                                   |
| `postgresql_pgdg_only_installed_version` | `true`                  | After installing the PGDG repository package, disable its repositories for other PostgreSQL versions (`pgdg-common` stays). On EL7 the PostgreSQL 12 and 13 repositories return 410 Gone, which makes a plain `yum update` fail |

Each entry of `postgresql_databases` takes `database_name`, `user_name` (the
owner) and `user_password`, as `postgresql_database` does, plus two optional
keys:

- `users`: the users allowed to connect, defaulting to `[user_name]`. Users
  other than `user_name` must be created separately.
- `client_addresses`: the `pg_hba.conf` addresses they may connect from (a CIDR,
  or an IP address and mask), defaulting to `postgresql_connection.client_ip`
  and `postgresql_connection.subnet_mask`.

For example, a server with one database per consumer, password authentication
over TLS and no client certificates:

```yaml
postgresql_auth_method: scram-sha-256
postgresql_ssl_verify_client: false
postgresql_extra_config:
  password_encryption: scram-sha-256
  ssl_min_protocol_version: TLSv1.2
  standard_conforming_strings: true
postgresql_databases:
  - database_name: some_database
    user_name: some_database_owner
    user_password: "{{ some_database_password }}"
    users: [some_database_owner, some_database_readonly]
    client_addresses: [127.0.0.1/32, 10.0.0.1/32]
```

### Deleting old backups and logs

The nightly backups and PostgreSQL's own logs are kept for ever unless you set
`postgresql_cleanup_enabled: true`. The role then deletes old ones each time it
runs, and sets up a cron job to do so at 04:00 every night.

| Name                               | Default                            | Description                                                                       |
| ---------------------------------- | ---------------------------------- | --------------------------------------------------------------------------------- |
| `postgresql_cleanup_enabled`       | `false`                            | Delete old backups and logs                                                       |
| `postgresql_backup_retention_days` | `90`                               | Days to keep the nightly backups in `postgresql_backup.directory`, and their logs |
| `postgresql_log_retention_days`    | `90`                               | Days to keep the server logs in `postgresql.log_directory`                        |
| `postgresql_cleanup_script`        | `/var/lib/pgsql/run_db_cleanup.sh` | Where to put the script                                                           |

- **Only files named like the nightly backups are deleted,** for the databases
  in `postgresql_databases`. Anything else in the folder is kept, including the
  dumps the XNAT role takes before an upgrade.
- **If a database has no backup within the retention period, all its backups are
  kept.** The nightly job has probably stopped working.
- The first run deletes everything that has built up. To see what would go, run
  the script with `--dry-run` as the `postgres` user.
- Setting `postgresql_cleanup_enabled` back to `false` doesn't remove the cron
  job. Remove "postgresql cleanup" from the `postgres` user's crontab.

### Required variables for the PostgreSQL client

| Name                                                          | Description                                           |
| ------------------------------------------------------------- | ----------------------------------------------------- |
| `postgresql_client_configuration.server_certificate_filename` | Where to copy the server certificate to on the client |

Note, if `postgresql_use_ssl` is set to `true`, you can use
[`mirsg.infrastructure.ssl_certificates`](../ssl_certificates/README.md) to
generate an SSL certificate.

## Example Playbook

To use this role with a dual-server setup (a dartase `db` and a web server
`web`) you must first:

- stop any running PostgreSQL service
- create a SSL certificate for the client if using SSL:

```yaml
- name: Disable default postgresl module and install rpm key
  hosts: all
  become: true
  gather_facts: true
  tasks:
    - name: Disable default postgresl module and install rpm key on RedHat 8+
      when:
        ansible_facts['os_family'] == "RedHat" and
        ansible_facts['distribution_major_version'] is version('7', '>')
      block:
        - name: Disable default Postgres module # noqa command-instead-of-module
          ansible.builtin.command: yum module disable -y postgresql
          register: disable_postgresql_module
          changed_when:
            - "'Disabling modules:' in disable_postgresql_module.stdout"

        - name: Import postgresql rpm key
          ansible.builtin.rpm_key:
            state: present
            key: "{{ postgresql_rpm_gpg_key_pgdg_x86_64 }}"

- name: Create client SSL certificate
  hosts: web
  become: true
  gather_facts: true
  tasks:
    - name: Install openssl
      ansible.builtin.yum:
        name: openssl
        state: present

    - name: Create self-signed SSL certificate for the client
      ansible.builtin.include_role:
        name: "mirsg.infrastructure.ssl_certificates"
      vars:
        ssl_certificate: "{{ postgresql_client_ssl_certificate }}"
```

You can then use this role to install and configure PostgreSQL on a server:

```yaml
- name: Create and setup a postgresql database
  hosts: db
  become: true
  gather_facts: true
  tasks:
    - name: Create and setup a postgresql database
      ansible.builtin.include_role:
        name: "mirsg.infrastructure.postgresql"
```
