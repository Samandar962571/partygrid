# Play anywhere — no PC server required

Your PC no longer needs to stay on if the Python game server runs on an internet host. The server is still necessary: it synchronizes player positions, room codes, rules, scores, private roles, and tournaments. The lightweight 2D graphics render in each player's browser.

PartyGrid provides a Dockerfile and optional Render Blueprint (render.yaml), but **no live internet server has been deployed with this ZIP**.

## A free hobby option: Render Web Service
1. Create a new GitHub repository (private is fine) and upload the extracted PartyGrid-v8 folder's **contents**, including Dockerfile, render.yaml, Python files and web folder. Don't upload private information or credentials.
2. Go to https://render.com/ and sign in. Create a Web Service from the GitHub repository; use runtime **Docker** and choose **Free** if available. The included render.yaml can also be used as a Blueprint.
3. Use one instance; the Dockerfile uses the PORT environment variable (defaults to 8765 locally). Health check path: `/health`.
4. After successful deployment, open the service's actual HTTPS URL, create a room and share the link + room code with friends. A phone using mobile data or another Wi-Fi network can join the hosted game.
5. For shared-screen mode, QR codes on the hosted service use the same HTTPS address as the display.

## What free hosting means
- Render's current Free service sleeps after 15 minutes without incoming traffic. The next request wakes it, usually about a minute. A restart clears rooms and tournaments because they're held in memory.
- Free monthly compute, bandwidth and build limits apply. Use the service dashboard to review usage and check that the Free instance is selected. Paid always-on hosting may be preferable for frequent, low-latency sessions. Do not configure artificial keep-alive traffic just to avoid free-plan limits.
- A free hobby host may lag, especially with distant players. Network polling is compressed when supported; the game is built for a small friend group rather than public matchmaking. Keep the host in a geographically suitable region if offered.
- Room codes keep sessions separate, but the service URL itself is public. This prototype is not designed for hostile public traffic; choose a reputable HTTPS host with access controls/rate limits, avoid posting your codes and do not collect sensitive information. For a serious public release use a hardened production server, stronger abuse protections and appropriate monitoring.

Official Render docs (checked 26 Dec 2026):
- https://render.com/docs/free
- https://render.com/docs/web-services
- https://render.com/docs/your-first-deploy
