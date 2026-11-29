# Hop connection server

A tiny Cloudflare Worker that lets your devices find each other over the internet. You set it up once;
it runs on Cloudflare's free plan.

**What it does:** your computers check in with it under a 9-digit ID, and it serves the viewer page at
an `https://` address. When you connect, it passes one "hello" message each way. After that, video,
control, clipboard and files go **directly between your devices, encrypted end to end**. The password
is checked by your computer itself, so it never passes through the server.

## Set it up (about 3 minutes, no tools needed)

[![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/Nikita-Shulga/Hop/tree/main/cloud)

1. Click the button above, or **Create** in Hop's Internet access card.
2. Sign in to Cloudflare, or create a free account.
3. Press **Deploy**. When it finishes, Cloudflare shows your server's address, such as
   `https://hop.yourname.workers.dev`.
4. Paste it into Hop. Your other computers on the same Wi-Fi offer to use it with one click.

### Or with the command line

You need [Node.js](https://nodejs.org) and a free [Cloudflare account](https://dash.cloudflare.com/sign-up).

```bash
cd cloud
npm install
npx wrangler login      # opens your browser: sign in to Cloudflare and allow access
npm run deploy
```

The last command prints your server's address, for example
`https://hop.yourname.workers.dev`. Then:

1. On each computer, open Hop, turn on **Internet access**, and paste that address when asked
   (it's saved; change it later in **Settings > Internet access**). If you build the apps yourself, you can
   preset it by creating `static/cloud.json` containing `{"url": "https://…"}`; that file is git-ignored,
   so your server never ends up in a public repository.
2. On any device, anywhere, open that address, enter the computer's **ID** and **password** (shown in
   Hop), and connect.

## Cost

Everything here fits Cloudflare's free plan: Workers (100,000 requests a day), Durable Objects with
SQLite storage, and the static viewer files. An idle computer costs nothing (its connection "hibernates"),
and connecting uses only a handful of requests.

## Add the relay for connections from other networks

Most connections go directly between your devices. Many networks don't allow that: home internet behind
your provider's shared address (CGNAT, common on mobile broadband and some fibre plans), mobile data,
hotel and office Wi-Fi. Then the connection fails with *"Couldn't reach that computer directly."* Hop's
window says so under **Internet access** when your server has no relay. Adding Cloudflare's relay (TURN)
takes two minutes in the dashboard; no command line needed:

1. In the Cloudflare dashboard, open **Realtime → TURN Server** and **Create** a TURN key. Copy its
   **Turn Token ID** and its **API Token** (shown only once).
2. Open **Workers & Pages →** your Hop server **→ Settings → Variables and Secrets** and **Add** two
   variables of type **Secret**:
   - `TURN_KEY_ID` = the Turn Token ID
   - `TURN_KEY_API_TOKEN` = the API Token
3. **Deploy**. Nothing changes on your computers: Hop asks the server for the relay on every connection,
   and the warning in Hop's window disappears.

With the command line instead: `npx wrangler secret put TURN_KEY_ID` and
`npx wrangler secret put TURN_KEY_API_TOKEN` in this folder.

Only people with your private address (`/k/<key>`) get relay details, so strangers can't use it.
Relay traffic is **free for the first 1,000 GB a month, then $0.05 per GB** (Cloudflare's pricing). It is
only used when a direct connection is impossible. Without these secrets nothing is ever relayed, so there
is nothing to pay.

## Updating your server

Secrets and your private address survive updates. To update a server you made with the command line,
run `npm run deploy` again here. If your Worker has a different name than `hop` (for example one you
renamed or created earlier), deploy to it by name so its address stays the same:
`npx wrangler deploy --name <your-worker-name>` (after `npm run build`).

## Try it locally

```bash
npm run dev             # http://127.0.0.1:8787
```

Point a host at it with Settings → Internet access → `http://127.0.0.1:8787` (allowed for testing).
