# soundClaudio

The hub for Marco's record-shop tools. The hub holds the djAdmin website and its Cloudflare worker, and it links the three apps as git submodules.

| Folder | What it is |
|---|---|
| `trackClaudio/` | djAdmin tracker (Apps Script backend, orders, arrivals, totals) |
| `labClaudio/` | labels app (local service on this Mac, 127.0.0.1:8766) |
| `crateClaudio/` | shelving (coming soon) |
| `site/`, `worker/`, `wrangler.jsonc` | the website (worker name `djadmin`), with its history carried over from trackClaudio |

`site/hub.html` is a start page that links to all of the above.

## Clone

```sh
git clone --recurse-submodules https://github.com/mrc107/soundClaudio.git
```

If you cloned without that flag, run `git submodule update --init` to fetch the sub-repos.

## How to bump a submodule

Each child is its own repo. The hub only records which commit of each child to use.

1. Work and commit inside the child, for example `cd labClaudio && git commit ... && git push`.
2. In the hub, record the new commit: `git add labClaudio && git commit -m "bump labClaudio"`.

## Tests

```sh
node --test tests
```
