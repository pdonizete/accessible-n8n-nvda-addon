# NVDA Add-on Store Submission Details & Pre-Filled Link

This document provides everything needed to submit **Accessible n8n** to the official NVDA Add-on Store (`nvaccess/addon-datastore`) and the NVDA Add-on community.

---

## 1. One-Click Pre-Filled Submission Link

Click the link below to open a pre-filled submission issue on the official NVDA Add-on Data Store:

👉 **[Submit Accessible n8n to NVDA Add-on Store](https://github.com/nvaccess/addon-datastore/issues/new?title=Add%20accessible_n8n%20v1.0.0&body=%23%23%20Add-on%20Submission%20Details%0A%0A-%20**Add-on%20ID%3A**%20accessible_n8n%0A-%20**Display%20Name%3A**%20Accessible%20n8n%20Workflow%20Manager%0A-%20**Version%3A**%201.0.0%0A-%20**Author%3A**%20Accessible%20Tools%20Team%0A-%20**Repository%3A**%20https%3A%2F%2Fgithub.com%2Faccessible-tools%2Faccessible-n8n-nvda-addon%0A-%20**Release%20URL%3A**%20https%3A%2F%2Fgithub.com%2Faccessible-tools%2Faccessible-n8n-nvda-addon%2Freleases%2Fdownload%2Fv1.0.0%2Faccessible_n8n-1.0.0.nvda-addon%0A-%20**SHA-256%3A**%20dce15a414f58f3e598b1e79da3e9f2af3d60d61e687a54eb382f9b558f192baf%0A-%20**Minimum%20NVDA%20Version%3A**%202023.1.0%0A-%20**Last%20Tested%20NVDA%20Version%3A**%202024.4.0%0A%0A%23%23%23%20Description%0AEnables%20visually%20impaired%20screen%20reader%20users%20to%20manage%2C%20build%2C%20run%2C%20test%2C%20and%20monitor%20n8n%20automation%20workflows%2C%20manage%20API%20credentials%2C%20and%20utilize%20workflow%20templates%20through%20an%20accessible%20keyboard-driven%20interface%20without%20requiring%20the%20graphical%20web%20canvas.)**

---

## 2. NVDA Add-on Store Metadata (JSON)

If submitting via Pull Request to `nvaccess/addon-datastore/addons/accessible_n8n/`, use the following metadata file (`addon.json`):

```json
{
  "addonId": "accessible_n8n",
  "displayName": "Accessible n8n Workflow Manager",
  "description": "Enables visually impaired screen reader users to manage, build, run, test, and monitor n8n automation workflows, manage API credentials, and utilize workflow templates through an accessible keyboard-driven interface without requiring the graphical web canvas.",
  "homepage": "https://github.com/accessible-tools/accessible-n8n-nvda-addon",
  "sourceUrl": "https://github.com/accessible-tools/accessible-n8n-nvda-addon",
  "maintainers": [
    {
      "name": "Accessible Tools Team",
      "url": "https://github.com/accessible-tools"
    }
  ],
  "versions": [
    {
      "version": "1.0.0",
      "url": "https://github.com/accessible-tools/accessible-n8n-nvda-addon/releases/download/v1.0.0/accessible_n8n-1.0.0.nvda-addon",
      "sha256": "dce15a414f58f3e598b1e79da3e9f2af3d60d61e687a54eb382f9b558f192baf",
      "minNVDAVersion": "2023.1.0",
      "lastTestedNVDAVersion": "2024.4.0"
    }
  ]
}
```

---

## 3. Package Verification Summary

- **Package Path:** `dist/accessible_n8n-1.0.0.nvda-addon`
- **File Size:** ~43.99 KB
- **Checksum Algorithm:** SHA-256
- **SHA-256 Value:** `dce15a414f58f3e598b1e79da3e9f2af3d60d61e687a54eb382f9b558f192baf`
