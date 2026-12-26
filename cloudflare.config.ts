// Static site only. Pass docs/ as the asset directory to cf deploy.
export default {
  worker: {
    name: "niji-type",
    compatibilityDate: "2026-12-26",
    domains: ["niji.yutat23.com"],
    workersDev: false,
    previewUrls: false,
    observability: {
      enabled: true,
      traces: { enabled: true },
    },
  },
};
