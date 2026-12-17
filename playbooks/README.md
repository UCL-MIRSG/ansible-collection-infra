# mirsg.infrastructure playbooks

This collection contains playbooks for deploying XNAT and setting up monitoring
of servers.

## Molecule setup

This collection is tested using Ansible Molecule.

Each playbook has its own Molecule configuration, which can be found in the
`ansible_collections/mirsg/infrastructure/playbooks/molecule/` folder.

See the top-level README for info on
[testing this collection](../README.md#testing-this-collection).

## Adding a new playbook

To add a new playbook to this collection, you will need to:

1. add the playbook to the `playbooks/` folder
2. add a molecule configuration for the playbook to the `playbooks/molecule/`
   folder
3. add a workflow for the playbook to the `.github/workflows` folder

### Add a new playbook to the playbooks folder

The playbooks in an Ansible Collection are the same as any other playbook - no
special setup is required. If you create a playbook
`ansible_collections/mirsg/infrastructure/playbooks/my_playbook.yml`, you will
be able to run the playbook using `ansible-playbook`:

```bash
ansible-playbook mirsg.infrastructure.my_playbook
```

or include it within another playbook:

```yaml
- name: Run my_playbook
  ansible.builtin.import_playbook: mirsg.infrastructure.my_playbook
```

### Add a molecule configuration

Create CentOS 7, RockyLinux 9, and AlmaLinux 10 scenarios for your playbook in
`ansible_collections/mirsg/infrastructure/playbooks/molecule`. See the
`mirsg.infrastructure.install_monitoring`
[CentOS 7](./molecule/centos7_monitoring/),
[RockyLinux 9](./molecule/rocky9_monitoring/), and
[AlmaLinux 10](./molecule/alma10_xnat/) scenarios for an example configuration.

Add the `converge.yml` playbook to a shared `resources` subfolder:
`molecule/resources/my_playbook/converge.yml`.

If necessary, add inventory `group_vars` to the shared `resources` subfolder:
`molecule/resources/my_playbook/inventory/group_vars`. for your playbook.

You may also need to add `prepare` or `verify` playbooks. These can be added to
the the same shared `resources` folder.

You will need to update the `molecule.yml` configuration file with the correct
paths to these playbooks.

### Add a GitHub Workflow

You should add a GitHub workflow for your new playbook to
`.github/workflows/molecule-my-playbook.yaml`. The workflow should follow this
format:

```yaml
name: Test my_playbook
on:
  pull_request:
    paths:
      - "playbooks/my_playbook.yml"
      - ".github/workflows/molecule-role-used-in-playbook.yaml"

jobs:
  molecule-my_playbook:
    uses: UCL-MIRSG/.github/actions/molecule-test@v0
    with:
      tests-path: ansible_collections/mirsg/infrastructure/playbooks
```

This uses the
[`UCL-MIRSG/.github/actions/molecule-test` composite action](https://github.com/UCL-MIRSG/.github/blob/main/actions/molecule-test/action.yml)
to run molecule on the relevant role.

## Playbooks

| Playbook                                                 | Description                                                                                                                                                                                                                                                                    |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [install_monitoring.yml](./install_monitoring.yml)       | Playbook for installing Dockerised deployment of Prometheus on the monitoring server and `node_exporter` on each of the client servers to be monitored.                                                                                                                        |
| [install_nginx.yml](./install_nginx.yml)                 | Playbook for installing, upgrading or reconfiguring only nginx on XNAT and OMERO web servers that are already deployed, with the same settings as `install_xnat.yml` and `install_omero.yml`.                                                                                  |
| [install_omero.yml](./install_omero.yml)                 | Playbook for installing OMERO.server and OMERO.web along with Postgresql in a separate host.                                                                                                                                                                                   |
| [install_xnat.yml](./install_xnat.yml)                   | Playbook for installing XNAT along with Postgresql in a separate host.                                                                                                                                                                                                         |
| [restart_xnat_or_omero.yml](./restart_xnat_or_omero.yml) | Playbook for restarting XNAT or OMERO (as well as the associated Postgresql service). To be used in the event of a system outage. To run a restart for OMERO make sure to set the `services_to_restart` variable when calling the playbook to `['omero-server', 'omero-web']`. |
| [setup_user_accounts.yml](./setup_user_accounts.yml)     | Playbook for adding MIRSG administrator accounts to the application and database hosts.                                                                                                                                                                                        |
| [upgrade_postgresql.yml](./upgrade_postgresql.yml)       | Playbook for running an upgrade of Postgresql.                                                                                                                                                                                                                                 |

## XNAT version compatibility

XNAT 1.10 is a major release that moves from Java 8 to Java 21 (and dcm4che 2
to 5) and needs newer versions of some plugins. It still runs on Tomcat 9 and
PostgreSQL 14.

`install_xnat.yml` uses the `install_java`, `tomcat`, `postgresql` and `xnat`
roles, so the versions they install must be compatible. The playbook first
checks the `xnat_version` is compatible with the `java_major_version` and
`xnat_pipeline_version`, and fails the run if the combination is not one of
these:

| `xnat_version`  | `xnat_pipeline_version` | `java_major_version` | `tomcat_version` | `postgresql_version` |
| --------------- | ----------------------- | -------------------- | ---------------- | -------------------- |
| 1.8.0 – 1.9.2.x | < 1.9.0 (e.g. 1.8.10)   | 8                    | 9.0.x            | 14                   |
| 1.9.3.0 – 1.9.x | >= 1.9.0 (e.g. 1.9.0)   | 8                    | 9.0.x            | 14                   |
| 1.10.0 – 1.10.x | >= 1.9.0 (e.g. 1.9.0)   | 21                   | 9.0.x            | 14                   |

Pipeline engine 1.9.0 is needed from XNAT 1.9.3.0 because it
[fixes communication with XNAT 1.9.3.0+](https://github.com/NrgXnat/xnat-pipeline-engine/releases/tag/1.9.0).

Where each variable is set:

- `xnat_version` and `xnat_pipeline_version`
  [default](../roles/xnat/defaults/main.yml) to `1.9.3.10` and `1.9.0` (the XNAT
  1.9.x profile)
- `java_major_version` [has no default](../roles/install_java/defaults/main.yml)
  in the `install_java` role. For XNAT hosts, `install_xnat.yml` sets it from
  `xnat_version` (21 for XNAT 1.10, 8 before) unless your inventory sets it.
- `tomcat_version` is pinned to a 9.0.x release in the
  [playbook group vars](./group_vars/xnat.yml).
- `postgresql_version` defaults to `14` in the
  [`postgresql` role](../roles/postgresql/defaults/main.yml)

The `xnat_version`, `xnat_pipeline_version`, `java_major_version` can be
overridden in your inventory `group_vars` for the `xnat` group.

Other defaults follow `xnat_version` too, so an inventory only needs to set
`xnat_version` to move between 1.9 and 1.10:

| Variable                       | XNAT 1.9                                                    | XNAT 1.10                                                       |
| ------------------------------ | ----------------------------------------------------------- | --------------------------------------------------------------- |
| `java_major_version`           | 8                                                           | 21                                                              |
| `xnat_plugin_urls`             | `xnat_plugin_urls_1_9` (OHIF 3.7.x, pipeline engine plugin) | `xnat_plugin_urls_1_10` (OHIF 3.8.x, no pipeline engine plugin) |
| `xnat_pipeline_engine_enabled` | true                                                        | false                                                           |
| `xnat_automation_enabled`      | true                                                        | false                                                           |

Server-specific plugins (`xnat_server_specific_plugin_urls`, such as Container
Service and batch-launch) are not defaults: set versions that suit the XNAT
release in your inventory. Container Service 3.9.0 needs XNAT 1.10.1 or later;
batch-launch 0.9.0 is the release for XNAT 1.10.

`postgresql_version` can be overridden in your inventory `group_vars` for any
group that contains both the web server and the database hosts.
