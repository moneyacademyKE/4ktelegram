# 🗺️ Project Roadmap

This roadmap outlines the evolution of the **4K Telegram Uploader**, moving from a monolithic script to a modular, feature-rich content migration suite.

## 🟢 Phase 1: Foundation & Reliability (Short-Term)
*Strengthen the core and align with the `tok` project architecture.*

- [ ] **Modularity Refactor**: Separate `upload_videos.py` into `uploader.py`, `database.py`, and `cli.py`.
- [ ] **History Tracking**: Implement a local SQLite database (`history.db`) to log successful uploads and prevent duplicates without deleting local files.
- [ ] **Enhanced Configuration**: Replace/Supplement `.env` with a `config.yaml` to allow tuning of worker counts, retry logic, and naming templates.

## 🔵 Phase 2: User Experience & Control (Mid-Term)
*Provide more visibility and management tools.*

- [ ] **CLI Subcommands**: Add `stats` (upload volume, success rates) and `dry-run` (preview what would be uploaded).
- [ ] **Custom Caption Templates**: Support placeholders like `{description} #TikTok #{user}` in captions.
- [ ] **Error Reporting**: Generate a summary report of failed uploads after each run.

## 🟣 Phase 3: Integration & Convergence (Long-Term)
*Bridge the gap between downloading and uploading.*

- [ ] **Tok-to-Cloud Integration**: Create an optional flow to trigger `tok`'s downloader from within this uploader.
- [ ] **Cloud Worker Feasibility**: Port the uploader to a serverless environment (Cloudflare Workers/Containers) as explored in previous research.
- [ ] **Web Dashboard**: Simple local web interface to monitor active uploads and manage channel mapping.

---

*Last Updated: 2026-03-30*
