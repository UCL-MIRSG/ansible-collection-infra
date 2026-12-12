# mirsg.infrastructure Ansible Collection

This repository contains the `mirsg.infrastructure` Ansible Collection. This
collection can be used to configure infrastructure for deploying XNAT and OMERO.

## Included content

### Playbooks

| Name                                                             | Description                                                                                               |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| [install_xnat.yml](playbooks/install_xnat.yml)                   | Install or upgrade XNAT on two-tier infrastructure with XNAT Container Service (Docker host and client).  |
| [install_omero.yml](playbooks/install_omero.yml)                 | Install OMERO.server and OMERO.web with a PostgreSQL database server.                                     |
| [install_nginx.yml](playbooks/install_nginx.yml)                 | Install and configure nginx on the XNAT web servers.                                                      |
| [install_monitoring.yml](playbooks/install_monitoring.yml)       | Configure a host to collect metrics from client machines.                                                 |
| [restart_xnat_or_omero.yml](playbooks/restart_xnat_or_omero.yml) | Check storage is mounted, then restart PostgreSQL and the XNAT or OMERO services.                         |
| [setup_user_accounts.yml](playbooks/setup_user_accounts.yml)     | Create OS user accounts a group of servers `target`, which defaults to `all`.                             |
| [upgrade_postgresql.yml](playbooks/upgrade_postgresql.yml)       | Upgrade PostgreSQL to a new major version on the database server, stopping the web service while it runs. |

To upgrade XNAT from 1.9 to 1.10, see
[Upgrading XNAT 1.9 to 1.10](docs/xnat-1.10-upgrade.md).

## Supported versions

| Collection version | Ansible                          | Control node Python | Managed hosts                         |
| ------------------ | -------------------------------- | ------------------- | ------------------------------------- |
| 1.x                | Ansible 9 (ansible-core 2.16.\*) | 3.10–3.12           | EL7 (XNAT), EL8 (OMERO), EL9 and EL10 |

The control node (the machine running `ansible-playbook`) and the managed hosts
have different Python requirements:

| Managed host | Default Python | Supported by ansible-core 2.16 |
| ------------ | -------------- | ------------------------------ |
| EL7          | 2.7            | Yes                            |
| EL8          | 3.6            | Yes                            |
| EL9          | 3.9            | Yes                            |
| EL10         | 3.12           | Yes                            |

ansible-core 2.16 is the last release supporting Python 2.7 and 3.6 on managed
hosts, so newer versions of Ansible are not supported while this collection
supports EL7 and EL8.

If an EL host is used as the control node, it needs a newer Python than its
default for ansible-core 2.16 (e.g. `python3.12` on EL8 or EL9). EL10's default
Python 3.12 can be used as-is.

Although not officially supported by ansible-core 2.16, Ansible 9.13.0 has been
used successfully on a Python 3.13 control node in our own deployments.

## External requirements

The Ansible collections this collection depends on are listed, with the
supported version ranges, in [galaxy.yml](galaxy.yml). They are installed
automatically when installing this collection with `ansible-galaxy`.

The collection is tested with the exact versions in
[molecule_configs/requirements.yml](molecule_configs/requirements.yml). It is
recommended that deployments pin their dependencies to these versions in their
own `requirements.yml`, alongside a pinned version of this collection.

The `meta/*-requirements.yml` files are deprecated, are no longer used for
testing, and will be removed in a future release.

## Using this collection

This collection can be installed using the `ansible-galaxy` command-line tool:

ansible-galaxy collection install
<https://github.com/UCL-MIRSG/ansible-collection-infra.git>

It can also be included in a `requirements.yml` file and install it via
`ansible-galaxy collection install -r requirements.yml` using the format:

```yaml
collections:
  - name: mirsg.infrastructure
    source: https://github.com/UCL-MIRSG/ansible-collection-infra.git
    type: git
    version: main
```

## Using the playbooks

N.B. Ideally, changes to the infrastructure should be made via workflows.
However, in some cases it may be necessary to run the playbooks manually. For
example, for upgrading the postgresql version on the `ucl_test` server:

```shell
ansible-playbook mirsg.infrastructure.upgrade_postgresql -u <user> --ask-become-pass -l ucl_test -i environments/cs-production/xnat/hosts.yml --vault-password-file ~/.ucl_xnat-vault_password
```

The [upgrade_postgresql.yml](./playbooks/upgrade_postgresql.yml) playbook
prompts for the version to upgrade from and to upgrade to.

The following variable needs to be set:
`postgresql_upgrade_data_dir: “/var/lib/pgsql/{{ postgreql_upgrade_new_version }}/data”`

This is done in the group vars for the server you're updating i.e.
[ucl_test](https://github.com/UCL-MIRSG/UCLMedicalImagingEnv/blob/main/environments/cs-production/xnat/group_vars/ucl_test/vars)

## Testing this collection

[Ansible Molecule](https://ansible.readthedocs.io/projects/molecule/) and its
[Docker plugin](https://github.com/ansible-community/molecule-plugins) is used
to test the roles and playbooks in this collection.

To run the tests locally you will need to:

- clone this repository
- install Ansible Molecule and other test requirements
- install and start the [Docker Engine](https://docs.docker.com/engine/install/)
  or [Docker Desktop](https://www.docker.com/products/docker-desktop/) on MacOS,
  if you have not done so already
- if necessary (i.e. you are running Docker on Linux), add your user to the
  docker group in order to access the Docker Engine
- run the tests using Molecule

### Clone this repository

To test a collection, Molecule requires that it is in the path
`ansible_collections/<namespace>/<collection name>`. This means when you clone
this repository you must ensure it is in the path
`ansible_collections/mirsg/infrastructure`. The simplest way to do this is:

```shell
git clone git@github.com:UCL-MIRSG/ansible-collection-infra.git ansible_collections/mirsg/infrastructure
```

### Install Ansible Molecule

Before running the tests install Molecule, the Docker plugin, and the Python
Docker Engine API using `pip`:

```shell
python -m pip install molecule 'molecule-plugins[docker]' docker
```

### Testing the roles using Molecule

Each role has its own Molecule configuration, which can be found it the
`molecule/` folder of each role. Molecule base configurations are used to reduce
the amount of duplication in the setup for testing each role. There are three
base configurations, one for each operating system the
[Molecule scenarios](https://ansible.readthedocs.io/projects/molecule/configuration/#scenario)
test on: CentOS 7, RockyLinux 9 and AlmaLinux 10. The base configurations are in
the `ansible_collections/mirsg/infrastructure/molecule_configs` folder.

To run the tests for a specific role, first navigate the the role directory,
e.g.

```shell
cd ansible_collections/mirsg/infrastructure/roles/provision
```

Then invoke Molecule with a base config and corresponding scenario. To run the
tests on CentOS 7:

```shell
molecule --base-config ../../molecule_configs/centos7_base_config.yml test --scenario centos7
```

This command will:

- install the required Ansible roles and collections
- create a CentOS 7 container
- run the `molecule/prepare.yml` playbook (if it exists) to do any required
  setup for the role
- run the `molecule/converge.yml` playbook, which will run the role being tested
- run `molecule/converge.yml` a second time to check the role is
  [idempotent](https://docs.ansible.com/ansible/latest/reference_appendices/glossary.html#term-Idempotency)
- run `molecule/verify.yml` playbook (if it exists) to perform verification
- destroy the CentOS 7 container

To run the tests on Rocky 9 or Alma 10 instead:

```shell
molecule --base-config ../../molecule_configs/rocky9_base_config.yml test --scenario rocky9
molecule --base-config ../../molecule_configs/alma10_base_config.yml test --scenario alma10
```

### Inspecting the Container

If the `molecule test` command fails at any stage, the container is immediately
destroyed. This is due to the pre-defined sequence of actions the Molecule take
when the `molecule test` command is invoked.

If you would like to be able to access the test container, you should instead
use the `molecule converge` command. To run this on CentOS 7:

```shell
molecule --base-config ../../molecule_configs/centos7_base_config.yml converge --scenario centos7
```

This will install necessary Ansible roles and collections, create the test
container, and run the molecule playbooks. If the deployment fails, the
container is not destroyed.

#### Access the container

Once the command has finished running, you can access the container using the
name of the scenario. To access the container for the `centos7` scenario:

```shell
molecule --base-config ../../molecule_configs/centos7_base_config.yml login --scenario centos7
```

If testing a role or playbook where Molecule creates multiple containers,
individual hosts can be accessed using the `--host` flag:

```shell
molecule --base-config ../../molecule_configs/centos7_base_config.yml login --scenario centos7_monitoring --host mserv
```

#### Destroy the container

If you use the `molecule converge` command, you must remember to destroy the
container, network, and volumes yourself. You can do this using the
`molecule destroy` command:

```shell
molecule --base-config ../../molecule_configs/centos7_base_config.yml  destroy --scenario centos7
```

### Test a playbook

Playbooks in the collection can also be tested using Molecule. The Molecule
configuration for playbooks is in the
`ansible_collections/mirsg/infrastructure/playbooks/molecule` folder.

An example of how to setup testing for a playbook can be seen by looking at the
tests for the `mirsg.install_monitoring` playbook in this collection. This is
tested on CentOS 7 and RockyLinux 9 using the
[centos7_monitoring](./playbooks/molecule/centos7_monitoring/) and
[rocky9_monitoring](./playbooks/molecule/rocky9_monitoring/) scenarios.

An inventory and associated group variables can be found in
[playbooks/molecule/resources/monitoring/inventory](./playbooks/molecule/resources/monitoring/inventory/).
Testing the playbook also requires its own
[converge.yml](./playbooks/molecule/resources/monitoring/converge.yml), and
optional `prepare.yml` and `verify.yml` playbooks. Running the tests then
proceeds as with testing the roles:

```shell
molecule test --scenario centos7_monitoring
```

Alternative you can use `molecule converge` to avoid destroying the container,
as [described above](#inspecting-the-container).

> [!TIP] If you run `molecule converge` on XNAT or OMERO scenarios, you can
> access the XNAT web UI at `http://localhost:8080` and the OMERO web UI at
> `http://localhost:8080/webclient`.

### Integration tests

When a PR that modifies a role or playbook is opened, the changes are
[tested](.github/workflows/) by deploying that role using GitHub Actions. See
the [`molecule-firewalld` workflow](.github/workflows/molecule-firewalld.yaml)
for an example.

## Code style and formatting

[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)](https://github.com/pre-commit/pre-commit)

This repo has `pre-commit` hooks enabled, for instructions see
<https://github.com/UCL-MIRSG/.github/tree/main/prek>.

## Releasing a new version

The collection version in [`galaxy.yml`](galaxy.yml) must match the release tag,
because `ansible-galaxy` reads the version from `galaxy.yml` at the tagged
commit when installing the collection from git. Releases are therefore created
by a workflow rather than manually. Versioning follows
[semantic versioning](https://semver.org/) (e.g. `1.57.0`), and tags do not have
a `v` prefix. To make a new release:

1. Run the [Prepare release workflow](.github/workflows/prepare-release.yaml)
   from the Actions tab ("Run workflow"), choosing whether to increment the
   "major", "minor" or "patch" version. This opens a `release/<version>` PR that
   bumps the version in `galaxy.yml`.
2. Review and merge the PR. The
   [Create release workflow](.github/workflows/create-release.yaml) then tags
   the merge commit with the version and publishes a GitHub release with
   generated release notes.

Do not create tags or releases manually. Tag creation is restricted to the
GitHub App used by the Create release workflow.

## License

This collection is licensed and distributed under the BSD 3-Clause License.

## Author Information

This collection was created by the
[Medical Imaging Research Software Group](https://www.ucl.ac.uk/advanced-research-computing/expertise/research-software-development/medical-imaging-research-software-group)
at [UCL](https://www.ucl.ac.uk/).
