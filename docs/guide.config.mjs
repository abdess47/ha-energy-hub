// What makes this guide this project's: everything else is the same in every ha-* user guide.
export default {
  name: "Energy Hub",
  repo: "ha-energy-hub",
  // The project's accent on the showcase site (projects.yaml)
  accent: "#ef9f27",
  // Paths in the repository
  icon: "custom_components/energy_hub/brand/icon.png",
  ogImage: "screenshots/light-overview.png",
  // The three icons of the illustrated header (mdi names): the big one in the middle, then left and right
  scene: ["mdiSolarPanel", "mdiTransmissionTower", "mdiBatteryCharging"],
  // The captures are named light-<name>.png and dark-<name>.png
  shot: (name, dark) => `${dark ? "dark" : "light"}-${name}`,
};
