const STATES = {
  On: { label: "Running", className: "on" },
  Idle: { label: "Idling", className: "idle" },
  Off: { label: "Off", className: "off" },
};
const UNKNOWN = { label: "Unknown", className: "off" };

const STYLE = `
  ha-card { padding: 16px; }
  .row {
    display: flex;
    align-items: center;
    padding: 8px 0;
    border-bottom: 1px solid var(--divider-color, #e0e0e0);
  }
  .row:last-child { border-bottom: none; }
  ha-icon { margin-right: 12px; }
  .name { flex: 1; font-weight: 500; }
  .status { font-size: 0.9em; }
  .on { color: var(--success-color, #4caf50); }
  .idle { color: var(--warning-color, #ffa600); }
  .off { color: var(--secondary-text-color, #727272); }
  .missing { color: var(--error-color, #db4437); font-style: italic; }
`;

class SamsaraTrackerCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
  }

  // Home Assistant builds the visual editor from this.
  static getConfigForm() {
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        {
          name: "entities",
          required: true,
          selector: {
            entity: {
              multiple: true,
              filter: [{ integration: "samsara_tracker", domain: "binary_sensor" }],
            },
          },
        },
      ],
    };
  }

  static getStubConfig(hass) {
    const entities = Object.values(hass.entities || {})
      .filter((e) => e.platform === "samsara_tracker")
      .map((e) => e.entity_id)
      .filter((id) => id.startsWith("binary_sensor."));
    return { entities };
  }

  setConfig(config) {
    if (!Array.isArray(config.entities)) {
      throw new Error("You need to define 'entities' as a list of binary_sensor entity ids");
    }
    this._config = config;
    this._shown = undefined;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  getCardSize() {
    return (this._config?.entities?.length || 1) + 1;
  }

  _render() {
    if (!this._hass || !this._config) {
      return;
    }
    // Home Assistant calls this on every change in the home, so skip the others.
    const states = this._config.entities.map((id) => this._hass.states[id]);
    if (this._shown && states.every((state, i) => state === this._shown[i])) {
      return;
    }
    this._shown = states;

    const style = document.createElement("style");
    style.textContent = STYLE;
    const card = document.createElement("ha-card");
    card.header = this._config.title || "Vehicle Fleet";
    this._config.entities.forEach((id, i) => card.append(this._row(id, states[i])));
    this.shadowRoot.replaceChildren(style, card);
  }

  // Names come from Samsara, so they are only ever added as text, never as HTML.
  _row(entityId, stateObj) {
    const row = document.createElement("div");
    row.className = "row";
    const icon = document.createElement("ha-icon");
    const name = document.createElement("span");
    name.className = "name";
    row.append(icon, name);

    if (!stateObj) {
      row.classList.add("missing");
      icon.setAttribute("icon", "mdi:help-circle-outline");
      name.textContent = `${entityId} (not found)`;
      return row;
    }

    const known = stateObj.state === "on" || stateObj.state === "off";
    const fallback = stateObj.state === "on" ? STATES.On : STATES.Off;
    const { label, className } = known
      ? STATES[stateObj.attributes.engine_state] || fallback
      : UNKNOWN;
    icon.setAttribute("icon", "mdi:engine");
    icon.className = className;
    name.textContent = stateObj.attributes.friendly_name || entityId;
    const status = document.createElement("span");
    status.className = `status ${className}`;
    status.textContent = label;
    row.append(status);
    return row;
  }
}

if (!customElements.get("samsara-tracker-card")) {
  customElements.define("samsara-tracker-card", SamsaraTrackerCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "samsara-tracker-card",
    name: "Samsara Vehicle Tracker",
    description: "Shows which vehicles are running, idling or off.",
  });
}
