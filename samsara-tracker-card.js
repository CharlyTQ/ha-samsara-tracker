class SamsaraTrackerCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
  }

  setConfig(config) {
    if (!config.entities || !Array.isArray(config.entities)) {
      throw new Error("You need to define 'entities' as a list of binary_sensor entity ids");
    }
    this._config = config;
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

    const rows = this._config.entities
      .map((entityId) => {
        const stateObj = this._hass.states[entityId];

        if (!stateObj) {
          return `
            <div class="row unavailable">
              <ha-icon icon="mdi:help-circle-outline"></ha-icon>
              <span>${entityId} (not found)</span>
            </div>`;
        }

        const isOn = stateObj.state === "on";
        const name = stateObj.attributes.friendly_name || entityId;

        return `
          <div class="row">
            <ha-icon icon="mdi:engine" class="${isOn ? "icon-on" : "icon-off"}"></ha-icon>
            <span class="name">${name}</span>
            <span class="status ${isOn ? "status-on" : "status-off"}">
              ${isOn ? "Running" : "Off"}
            </span>
          </div>`;
      })
      .join("");

    this.shadowRoot.innerHTML = `
      <style>
        ha-card { padding: 16px; }
        .row {
          display: flex;
          align-items: center;
          padding: 8px 0;
          border-bottom: 1px solid var(--divider-color, #e0e0e0);
        }
        .row:last-child { border-bottom: none; }
        ha-icon { margin-right: 12px; }
        .icon-on { color: var(--success-color, #4caf50); }
        .icon-off { color: var(--disabled-text-color, #9e9e9e); }
        .name { flex: 1; font-weight: 500; }
        .status { font-size: 0.9em; }
        .status-on { color: var(--success-color, #4caf50); }
        .status-off { color: var(--disabled-text-color, #9e9e9e); }
        .unavailable { color: var(--error-color, #db4437); font-style: italic; }
      </style>
      <ha-card header="${this._config.title || "Vehicle Fleet"}">
        ${rows}
      </ha-card>
    `;
  }
}

customElements.define("samsara-tracker-card", SamsaraTrackerCard);
