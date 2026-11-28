# Server System Details Dashboard on AWS EC2

A small full-stack project hosted on an **Amazon Linux 2023 EC2 instance**. A **Python** backend reads live system details from Linux, **Apache** serves the **HTML** frontend and reverse proxies API calls to Python, and **PM2** keeps the Python service running.

The page auto-refreshes every 3 seconds and shows hostname, private IP, OS, kernel, CPU cores, load average, memory, disk, uptime, Python version and server time.

![Output](screenshots/output.png)

---

## Architecture

```mermaid
flowchart LR
    A[Browser] -->|HTTP port 80| B[Apache httpd]
    B -->|"/" serves| C["/var/www/html/index.html"]
    B -->|"/data" reverse proxy| D["Python app.py<br/>127.0.0.1:5000"]
    D -->|reads| E["/proc/meminfo, /proc/uptime, /proc/loadavg"]
    F[PM2] -.keeps alive.-> D
```

- The browser only talks to **Apache on port 80**.
- Python listens on **127.0.0.1:5000** only, so it is not exposed to the internet.
- The backend code lives in `/opt/system-info`, **outside the web root**, so nobody can download `app.py` from the browser.

---

## Tech stack

| Layer | Tool |
|---|---|
| Cloud | AWS EC2 (t3.micro, Amazon Linux 2023, us-east-1) |
| Web server / reverse proxy | Apache HTTP Server (httpd) |
| Backend | Python 3 (built-in `http.server`, no pip packages) |
| Process manager | PM2 |
| Frontend | HTML, CSS, JavaScript (`fetch` API) |

---

## Project structure

```
system-info-dashboard/
├── app.py                # Python backend (returns system details as JSON)
├── index.html            # Frontend page
├── system-info.conf      # Apache reverse proxy config
├── screenshots/          # Images used in this README
└── README.md
```

---

## Step-by-step setup

### 1. Launch the EC2 instance

- Name: `webserver`
- AMI: **Amazon Linux 2023**
- Instance type: **t3.micro** (free tier eligible)
- Security Group: allow **SSH (22)** and **HTTP (80)**. Port 5000 stays closed.

![Launching the instance](screenshots/1_creating-1-instance.png)

Once launched, the instance shows **Running** with **3/3 checks passed**.

![Instance running](screenshots/2_created-instance.png)

### 2. Connect and update the server

```bash
sudo dnf update -y
python3 --version
```

### 3. Create the Python backend

```bash
sudo mkdir -p /opt/system-info
sudo nano /opt/system-info/app.py      # paste the code from app.py
```

The backend returns system details as JSON at `/data` on `127.0.0.1:5000`.

### 4. Install Node.js and PM2

```bash
sudo dnf install -y nodejs npm
sudo npm install -g pm2
pm2 -v
```

### 5. Run the backend with PM2

```bash
cd /opt/system-info
pm2 start app.py --interpreter python3 --name system-info
pm2 save
pm2 startup systemd      # run the command it prints, then: pm2 save
```

Test the backend directly:

```bash
curl localhost:5000/data
```

### 6. Install Apache

```bash
sudo dnf install -y httpd
httpd -v
```

### 7. Add the frontend

```bash
sudo nano /var/www/html/index.html     # paste the code from index.html
sudo chmod 644 /var/www/html/index.html
```

### 8. Configure the reverse proxy

```bash
sudo nano /etc/httpd/conf.d/system-info.conf
```

```apache
ProxyPass "/data" "http://127.0.0.1:5000/data"
ProxyPassReverse "/data" "http://127.0.0.1:5000/data"
```

### 9. Test the config and start Apache

```bash
sudo apachectl configtest        # should print: Syntax OK
sudo systemctl start httpd
sudo systemctl enable httpd
```

Check the proxy works:

```bash
curl localhost/data
```

### 10. Open the page

Visit `http://<EC2-PUBLIC-IP>` in the browser.

![Output](screenshots/output.png)

---

## Commands used

![Commands history](screenshots/commands.png)

---

## How it works

1. The browser opens `http://<public-ip>/` and Apache returns `index.html` from `/var/www/html`.
2. JavaScript calls `fetch("/data")` every 3 seconds.
3. Apache forwards `/data` to the Python service on `127.0.0.1:5000` using `ProxyPass`.
4. Python reads Linux files (`/proc/meminfo`, `/proc/uptime`, `/proc/loadavg`) and returns JSON.
5. The page updates the table with the new values.

---

## Troubleshooting

| Problem | What to check |
|---|---|
| Page does not open | Security Group allows port 80; `sudo systemctl status httpd` |
| "Could not reach the server" on the page | `pm2 list` and `curl localhost:5000/data` |
| 503 from `/data` | Apache cannot reach Python, so confirm PM2 shows `online` |
| PM2 app shows `errored` | `pm2 logs system-info --lines 30`; check the file path used in `pm2 start` |
| 403 Forbidden | `sudo chmod 644 /var/www/html/index.html` |

**Issue I faced:** `pm2 start` failed at first because I typed the wrong folder name (`/opt/sysinfo` instead of `/opt/system-info`). Fixed it by running the command from inside the correct folder.

---

## What I learned

- Launching and connecting to an EC2 instance, and configuring Security Groups
- Linux filesystem layout (`/opt`, `/var/www/html`, `/etc/httpd/conf.d`)
- Reading live system data from `/proc`
- Running a service with PM2 and making it survive reboots
- Apache as a **reverse proxy** to a backend service
- Why backend code should stay outside the web root

---

## Future improvements

- Add HTTPS with a domain and Let's Encrypt (Certbot)
- Add CPU usage, a top processes table, and usage progress bars
- Run it on multiple instances behind an Application Load Balancer
- Automate the whole setup with a bash script or user data

---

## Author

**Your Name**
GitHub: [@your-username](https://github.com/your-username)
