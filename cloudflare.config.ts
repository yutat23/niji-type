// Static site only. Pass docs/ as the asset directory to cf deploy.
export default {
  worker: {
    name: "niji-type",
    compatibilityDate: "2026-12-26",
    // Keep the old domain for TLS. The route in redirect/ handles its requests.
    domains: ["nijitype.yutat23.com", "niji.yutat23.com"],
    workersDev: false,
    previewUrls: false,
    observability: {
      enabled: true,
      traces: { enabled: true },
    },
  },
};
