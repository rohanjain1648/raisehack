/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Backend base URL for a static (e.g. Cloudflare Pages) deploy. Optional — defaults to "/api". */
  readonly VITE_API_BASE?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
