# Ansible deployment for flask_blog

## Prerequisites
- Control machine with Ansible installed (Linux/macOS or WSL recommended)
- SSH access to your server and sudo privileges
- On the server: Debian/Ubuntu with systemd and Nginx available

## Files
- `ansible.cfg`, `inventory.ini`
- `group_vars/all.yml` for variables (paths, ports, env)
- `deploy.yml` main playbook
- `templates/` for systemd, Nginx, and `.env`

## Quick start
1. Edit `ansible/inventory.ini` and set your server IP/user.
2. Edit `ansible/group_vars/all.yml` if needed (e.g., `server_name`, secrets).
3. From project root, run:

```bash
cd ansible
ansible-playbook -i inventory.ini deploy.yml
```

This playbook will:
- Install packages (python venv, pip, nginx)
- Sync the project to `{{ app_dir }}`
- Create a virtualenv and install `requirements.txt`
- Render `.env`, systemd service, and Nginx site
- Start/restart the app and reload Nginx

## Notes
- The service runs Gunicorn with `--factory 'app:create_app()'`.
- Static files are served by Nginx from `{{ app_dir }}/static`.
- If running Ansible on Windows, prefer WSL. The `synchronize` task uses `rsync`.
