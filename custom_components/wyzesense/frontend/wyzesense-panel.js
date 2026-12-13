const TEXT = {
  en: {
    add: "Add sensor",
    bridge: "USB bridge",
    connected: "Connected",
    disconnected: "Disconnected",
    connecting: "Connecting…",
    loading: "Loading…",
    auto: "detected automatically",
    reconnect: "Reconnect",
    settings: "Integration",
    unplugged: "The connection was lost. Check that the bridge is plugged in; it will reconnect on its own.",
    no_dongle: "The bridge was not found. Plug it in; it will connect on its own.",
    open_failed: "The bridge could not be opened: {error}. It will be retried automatically.",
    sensors: "Sensors",
    search: "Search by name, MAC or area",
    f_all: "All",
    f_active: "Open or active",
    f_attention: "Need attention",
    sensor: "Sensor",
    area: "Area",
    state: "State",
    battery: "Battery",
    signal: "Signal",
    last: "Last report",
    never: "No reports yet",
    no_area: "No area",
    low_battery: "Low battery",
    silent: "Not reporting",
    no_match: "No sensor matches.",
    empty_title: "No sensors yet",
    empty_text: "Pair the first one to start seeing doors, windows and motion here.",
    activity: "Recent activity",
    no_activity: "Openings and motion will appear here as they happen.",
    edit: "Edit sensor",
    name: "Name",
    detects: "Detects",
    by_type: "According to its type",
    save: "Save",
    cancel: "Cancel",
    close: "Close",
    remove: "Remove",
    view: "View history",
    remove_title: "Remove “{name}”?",
    remove_text: "It will be unpaired from the bridge and deleted from Home Assistant along with its entities. Automations that use it will stop working.",
    force: "Remove from Home Assistant only",
    force_text: "You can delete it from Home Assistant without unpairing it. If it is still paired, it will show up again the next time it reports.",
    scan_title: "Add a sensor",
    scan_1: "Keep the sensor near the bridge.",
    scan_2: "Press its reset button with a pin until the red light blinks three times.",
    scan_wait: "Searching… {s} s left",
    scan_found: "Sensor paired",
    scan_known: "This sensor was already paired",
    scan_none: "No sensor was found. Bring it closer to the bridge and press its reset button again.",
    scan_error: "The search failed: {error}",
    retry: "Search again",
    another: "Save and add another",
    done: "Save",
    saved: "Changes saved",
    removed: "Sensor removed",
    reloading: "The integration is not loaded. If it is restarting, this will update on its own.",
    e_not_connected: "The bridge is not connected.",
    e_scan_in_progress: "Wait for the search to finish.",
    e_unknown_sensor: "That sensor no longer exists.",
    e_delete_failed: "The bridge could not unpair the sensor ({error}).",
    e_other: "It could not be done: {error}",
    unknown: "Unknown",
    on_open: "Open", off_open: "Closed",
    on_motion: "Motion", off_motion: "No motion",
    on_occupancy: "Occupied", off_occupancy: "Free",
    on_moisture: "Wet", off_moisture: "Dry",
    on_lock: "Unlocked", off_lock: "Locked",
    on_vibration: "Vibration", off_vibration: "Still",
    c_door: "Door", c_window: "Window", c_garage_door: "Garage door", c_opening: "Opening",
    c_lock: "Lock", c_motion: "Motion", c_occupancy: "Occupancy", c_moisture: "Water leak",
    c_vibration: "Vibration",
    "m_Contact Sensor": "Contact sensor", "m_Motion Sensor": "Motion sensor",
    "m_Leak Sensor": "Leak sensor", m_Sensor: "Sensor",
  },
  es: {
    add: "Añadir sensor",
    bridge: "Puente USB",
    connected: "Conectado",
    disconnected: "Desconectado",
    connecting: "Conectando…",
    loading: "Cargando…",
    auto: "detectado automáticamente",
    reconnect: "Reconectar",
    settings: "Integración",
    unplugged: "Se perdió la conexión. Comprueba que el puente esté enchufado; se reconectará solo.",
    no_dongle: "No se encontró el puente. Enchúfalo; se conectará solo.",
    open_failed: "No se pudo abrir el puente: {error}. Se reintentará automáticamente.",
    sensors: "Sensores",
    search: "Buscar por nombre, MAC o área",
    f_all: "Todos",
    f_active: "Abiertos o activos",
    f_attention: "Requieren atención",
    sensor: "Sensor",
    area: "Área",
    state: "Estado",
    battery: "Batería",
    signal: "Señal",
    last: "Último aviso",
    never: "Aún sin avisos",
    no_area: "Sin área",
    low_battery: "Batería baja",
    silent: "Sin dar señal",
    no_match: "Ningún sensor coincide.",
    empty_title: "Todavía no hay sensores",
    empty_text: "Vincula el primero para ver aquí puertas, ventanas y movimiento.",
    activity: "Actividad reciente",
    no_activity: "Las aperturas y los movimientos aparecerán aquí cuando ocurran.",
    edit: "Editar sensor",
    name: "Nombre",
    detects: "Detecta",
    by_type: "Según su tipo",
    save: "Guardar",
    cancel: "Cancelar",
    close: "Cerrar",
    remove: "Eliminar",
    view: "Ver historial",
    remove_title: "¿Eliminar «{name}»?",
    remove_text: "Se desvinculará del puente y se borrará de Home Assistant junto con sus entidades. Las automatizaciones que lo usen dejarán de funcionar.",
    force: "Eliminar solo de Home Assistant",
    force_text: "Puedes borrarlo de Home Assistant sin desvincularlo. Si sigue vinculado, volverá a aparecer la próxima vez que dé un aviso.",
    scan_title: "Añadir un sensor",
    scan_1: "Mantén el sensor cerca del puente.",
    scan_2: "Pulsa su botón de reinicio con un alfiler hasta que la luz roja parpadee tres veces.",
    scan_wait: "Buscando… quedan {s} s",
    scan_found: "Sensor vinculado",
    scan_known: "Este sensor ya estaba vinculado",
    scan_none: "No se encontró ningún sensor. Acércalo más al puente y vuelve a pulsar su botón de reinicio.",
    scan_error: "La búsqueda falló: {error}",
    retry: "Buscar de nuevo",
    another: "Guardar y añadir otro",
    done: "Guardar",
    saved: "Cambios guardados",
    removed: "Sensor eliminado",
    reloading: "La integración no está cargada. Si se está reiniciando, esto se actualizará solo.",
    e_not_connected: "El puente no está conectado.",
    e_scan_in_progress: "Espera a que termine la búsqueda.",
    e_unknown_sensor: "Ese sensor ya no existe.",
    e_delete_failed: "El puente no pudo desvincular el sensor ({error}).",
    e_other: "No se pudo completar: {error}",
    unknown: "Desconocido",
    on_open: "Abierto", off_open: "Cerrado",
    on_motion: "Movimiento", off_motion: "Sin movimiento",
    on_occupancy: "Ocupado", off_occupancy: "Libre",
    on_moisture: "Mojado", off_moisture: "Seco",
    on_lock: "Desbloqueado", off_lock: "Bloqueado",
    on_vibration: "Vibración", off_vibration: "Quieto",
    c_door: "Puerta", c_window: "Ventana", c_garage_door: "Puerta de garaje", c_opening: "Apertura",
    c_lock: "Cerradura", c_motion: "Movimiento", c_occupancy: "Ocupación", c_moisture: "Fuga de agua",
    c_vibration: "Vibración",
    "m_Contact Sensor": "Sensor de contacto", "m_Motion Sensor": "Sensor de movimiento",
    "m_Leak Sensor": "Sensor de fugas", m_Sensor: "Sensor",
  },
};

const CLASSES = ["door", "window", "garage_door", "opening", "lock", "motion", "occupancy", "moisture", "vibration"];
const ICONS = {
  door: ["mdi:door-closed", "mdi:door-open"],
  window: ["mdi:window-closed", "mdi:window-open"],
  garage_door: ["mdi:garage", "mdi:garage-open"],
  opening: ["mdi:square", "mdi:square-outline"],
  lock: ["mdi:lock", "mdi:lock-open"],
  motion: ["mdi:motion-sensor-off", "mdi:motion-sensor"],
  occupancy: ["mdi:home-outline", "mdi:home"],
  moisture: ["mdi:water-off", "mdi:water"],
  vibration: ["mdi:crop-portrait", "mdi:vibrate"],
};
const LOW_BATTERY = 15;

function h(tag, props, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(props || {})) {
    if (value === undefined || value === null || value === false) continue;
    if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
    else if (key === "value") el.value = value;
    else el.setAttribute(key, value === true ? "" : value);
  }
  el.append(...children.flat(Infinity).filter((c) => c !== null && c !== undefined && c !== false));
  return el;
}

const icon = (name) => h("ha-icon", { icon: name, "aria-hidden": "true" });

const CSS = `
:host { display: block; min-height: 100%; background: var(--primary-background-color); color: var(--primary-text-color);
  font-family: var(--ha-font-family-body, Roboto, system-ui, sans-serif); font-size: 14px; line-height: 1.45; }
* { box-sizing: border-box; }
header { position: sticky; top: 0; z-index: 2; display: flex; align-items: center; gap: 8px; height: var(--header-height, 56px);
  padding: 0 16px; background: var(--app-header-background-color, var(--primary-color));
  color: var(--app-header-text-color, #fff); border-bottom: var(--app-header-border-bottom, none); }
h1 { flex: 1; margin: 0; font-size: 20px; font-weight: 400; }
h2 { margin: 0; font-size: 16px; font-weight: 500; }
main { display: grid; gap: 16px; max-width: 1200px; margin: 0 auto; padding: 16px; }
.card { background: var(--ha-card-background, var(--card-background-color, #fff)); overflow: hidden;
  border: 1px solid var(--ha-card-border-color, var(--divider-color)); border-radius: var(--ha-card-border-radius, 12px); }
button { font: inherit; color: inherit; cursor: pointer; }
button:disabled { opacity: .5; cursor: default; }
:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
header :focus-visible { outline-color: currentColor; }
.btn { display: inline-flex; align-items: center; justify-content: center; gap: 6px; min-height: 40px; padding: 0 16px;
  border: 1px solid var(--divider-color); border-radius: 20px; background: none; color: var(--primary-color);
  font-weight: 500; text-decoration: none; white-space: nowrap; }
.btn:hover:not(:disabled) { background: var(--secondary-background-color); }
.btn.main { background: var(--primary-color); border-color: transparent; color: var(--text-primary-color, #fff); }
.btn.main:hover:not(:disabled) { background: var(--primary-color); filter: brightness(1.08); }
.btn.danger { color: var(--error-color); }
.btn.main.danger, .btn.main.danger:hover:not(:disabled) { background: var(--error-color); color: #fff; }
header .btn { border-color: currentColor; color: inherit; }
header .btn:hover:not(:disabled) { background: rgba(127,127,127,.2); }
.menu { display: grid; place-items: center; width: 40px; height: 40px; margin-left: -8px; padding: 0; border: 0; background: none; }
.dim { color: var(--secondary-text-color); }
.num { font-variant-numeric: tabular-nums; }

.bridge { display: flex; flex-wrap: wrap; align-items: center; gap: 12px 24px; padding: 16px; }
.bridge .who { display: flex; align-items: center; gap: 12px; flex: 1 1 260px; min-width: 0; }
.bridge .actions { display: flex; flex-wrap: wrap; gap: 8px; }
.badge { display: grid; place-items: center; flex: none; width: 40px; height: 40px; border-radius: 50%;
  background: var(--secondary-background-color); color: var(--secondary-text-color); }
.badge.ok { color: var(--success-color); }
.badge.bad { color: var(--error-color); }
.badge.on { color: var(--state-binary_sensor-active-color, var(--warning-color)); }
.problem { padding: 12px 16px; border-top: 1px solid var(--divider-color); box-shadow: inset 4px 0 0 var(--error-color); }

.tools { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; padding: 16px; }
.tools h2 { margin-right: auto; }
input, select { font: inherit; min-height: 40px; width: 100%; padding: 0 12px; border-radius: 8px;
  border: 1px solid var(--input-outlined-idle-border-color, var(--divider-color));
  background: var(--card-background-color); color: var(--primary-text-color); }
.tools input { flex: 0 1 260px; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; }
.chip { min-height: 32px; padding: 0 12px; border: 1px solid var(--divider-color); border-radius: 8px; background: none; }
.chip[aria-pressed="true"] { border-color: var(--primary-color); color: var(--primary-color); font-weight: 500; }

.row { display: grid; align-items: center; gap: 4px 16px; width: 100%; padding: 10px 16px; text-align: left; border: 0;
  border-top: 1px solid var(--divider-color); background: none;
  grid-template-columns: minmax(200px, 2.4fr) minmax(90px, 1fr) minmax(110px, 1fr) 84px 84px minmax(120px, 1fr); }
button.row:hover { background: var(--secondary-background-color); }
button.row:focus-visible { outline-offset: -2px; }
.row.head { padding-block: 8px; color: var(--secondary-text-color); font-size: 12px; }
.id { display: flex; align-items: center; gap: 12px; min-width: 0; }
.id > div:last-child { min-width: 0; }
.name { font-weight: 500; overflow-wrap: anywhere; }
.sub { color: var(--secondary-text-color); font-size: 12px; }
.warn { color: var(--error-color); font-weight: 500; }
.active { font-weight: 500; }
.empty { display: grid; justify-items: center; gap: 12px; padding: 40px 16px; text-align: center; border-top: 1px solid var(--divider-color); }
.empty p { margin: 0; max-width: 44ch; }

.log { margin: 0; padding: 0 0 8px; list-style: none; max-height: 320px; overflow: auto; }
.log li { display: flex; gap: 16px; padding: 6px 16px; }
.log time { flex: 0 0 84px; color: var(--secondary-text-color); }
.log .name { flex: 0 1 320px; font-weight: 400; }

dialog { width: min(460px, calc(100vw - 32px)); max-height: calc(100dvh - 32px); padding: 24px; border: 0; overflow: auto;
  border-radius: var(--ha-dialog-border-radius, 24px); background: var(--card-background-color, #fff); color: var(--primary-text-color); }
dialog::backdrop { background: rgba(0,0,0,.5); }
dialog h2 { font-size: 20px; font-weight: 400; margin-bottom: 4px; overflow-wrap: anywhere; }
dialog form, dialog .body { display: grid; gap: 16px; margin-top: 16px; }
dialog p, dialog ol { margin: 0; }
dialog ol { display: grid; gap: 8px; padding-left: 20px; }
label { display: grid; gap: 4px; font-size: 12px; color: var(--secondary-text-color); }
label > * { font-size: 14px; }
.buttons { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; margin-top: 8px; }
.buttons .left { margin-right: auto; }
progress { width: 100%; height: 4px; appearance: none; border: 0; border-radius: 2px; overflow: hidden; background: var(--divider-color); }
progress::-webkit-progress-bar { background: var(--divider-color); }
progress::-webkit-progress-value { background: var(--primary-color); }
progress::-moz-progress-bar { background: var(--primary-color); }

@media (max-width: 800px) {
  main { padding: 8px; gap: 8px; }
  .row.head { display: none; }
  .row { grid-template-columns: 1fr auto; padding-block: 12px; }
  .row .c-state { text-align: right; }
  .row .c-area, .row .c-signal { display: none; }
  .row .c-last, .row .c-battery { font-size: 12px; color: var(--secondary-text-color); }
  .row .c-battery { order: 2; text-align: right; }
  .row .c-battery::before { content: attr(aria-label) " "; }
  .row .c-last { order: 1; padding-left: 52px; }
  .row .warn { color: var(--error-color); }
  .tools input { flex: 1 1 100%; order: 3; }
  .bridge .actions { flex: 1 1 100%; }
}
`;

class WyzeSensePanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._filter = "all";
    this._query = "";
    this._hub = undefined;
    this._busy = false;
  }

  set hass(hass) {
    const old = this._hass;
    this._hass = hass;
    if (!old) this._start();
    else if (old.areas !== hass.areas || old.language !== hass.language) this._render();
  }

  set narrow(narrow) {
    this._narrow = narrow;
    this._render();
  }

  connectedCallback() {
    if (this._hass) this._start();
  }

  disconnectedCallback() {
    clearInterval(this._clock);
    this._clock = undefined;
    if (this._unsub) this._unsub.then((unsub) => unsub()).catch(() => {});
    this._unsub = undefined;
  }

  _start() {
    if (this._unsub || !this.isConnected) return;
    this._unsub = this._hass.connection.subscribeMessage(
      (hub) => {
        this._hub = hub;
        this._render();
        this._updateScan();
      },
      { type: "wyzesense/subscribe" }
    );
    this._unsub.catch((err) => {
      this._hub = null;
      this._render();
      console.error("WyzeSense:", err);
    });
    this._clock = setInterval(() => this._render(), 30000);
    this._render();
  }

  t(key, values = {}) {
    const lang = (this._hass?.language || "en").split("-")[0];
    const text = (TEXT[lang] || TEXT.en)[key] ?? TEXT.en[key] ?? key;
    return text.replace(/\{(\w+)\}/g, (_, name) => values[name] ?? "");
  }

  _ago(seconds) {
    const diff = Date.now() / 1000 - seconds;
    const format = new Intl.RelativeTimeFormat(this._hass.language, { numeric: "auto" });
    if (diff < 45) return format.format(0, "second");
    if (diff < 3600) return format.format(-Math.max(1, Math.round(diff / 60)), "minute");
    if (diff < 86400) return format.format(-Math.round(diff / 3600), "hour");
    return format.format(-Math.round(diff / 86400), "day");
  }

  _clockTime(seconds) {
    return new Intl.DateTimeFormat(this._hass.language, { timeStyle: "medium" }).format(seconds * 1000);
  }

  _state(sensor, isOn = sensor.is_on) {
    if (isOn === null) return this.t("unknown");
    const cls = ["motion", "occupancy", "moisture", "lock", "vibration"].includes(sensor.device_class)
      ? sensor.device_class
      : "open";
    return this.t(`${isOn ? "on" : "off"}_${cls}`);
  }

  _icon(sensor) {
    return (ICONS[sensor.device_class] || ICONS.opening)[sensor.is_on ? 1 : 0];
  }

  _name(sensor) {
    return sensor.name || `WyzeSense ${sensor.label}`;
  }

  _area(sensor) {
    return this._hass.areas?.[sensor.area_id]?.name;
  }

  _model(sensor) {
    return [this.t(`m_${sensor.model}`), sensor.hw_version].filter(Boolean).join(" ");
  }

  _silent(sensor) {
    return sensor.last_seen !== null && Date.now() / 1000 - sensor.last_seen > sensor.offline_after;
  }

  _problems(sensor) {
    return [
      this._silent(sensor) && "silent",
      sensor.battery !== null && sensor.battery <= LOW_BATTERY && "low_battery",
    ].filter(Boolean);
  }

  _error(err) {
    const error = err?.message || err?.code || String(err);
    const key = `e_${err?.code}`;
    return key in TEXT.en ? this.t(key, { error }) : this.t("e_other", { error });
  }

  _toast(message) {
    this._fire("hass-notification", { message });
  }

  _fire(type, detail) {
    this.dispatchEvent(new CustomEvent(type, { detail, bubbles: true, composed: true }));
  }

  _navigate(event, path) {
    event.preventDefault();
    history.pushState(null, "", path);
    window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
  }

  _render() {
    if (!this._hass) return;
    if (!this._root) {
      this._root = h("div");
      this._dialog = h("dialog", { oncancel: (ev) => this._onCancel(ev), onclose: () => this._onClose() });
      this.shadowRoot.append(h("style", null, CSS), this._root, this._dialog);
    }
    const focused = this._root.contains(this.shadowRoot.activeElement) ? this.shadowRoot.activeElement : null;
    const key = focused?.getAttribute("data-key");
    const caret = focused?.selectionStart;
    const scroll = this._root.querySelector(".log")?.scrollTop;

    this._root.replaceChildren(this._renderHeader(), this._renderMain());

    if (scroll) this._root.querySelector(".log")?.scrollTo(0, scroll);
    if (key) {
      const again = [...this._root.querySelectorAll("[data-key]")].find((el) => el.getAttribute("data-key") === key);
      again?.focus({ preventScroll: true });
      if (again?.matches("input") && caret !== undefined) again.setSelectionRange(caret, caret);
    }
  }

  _renderHeader() {
    return h("header", null,
      this._narrow &&
        h("button", { class: "menu", "data-key": "menu", "aria-label": "Menu", onclick: () => this._fire("hass-toggle-menu") },
          icon("mdi:menu")),
      h("h1", null, "WyzeSense"),
      h("button", { class: "btn", "data-key": "add", disabled: !this._hub?.connected, onclick: () => this._openScan() },
        icon("mdi:plus"), this.t("add")));
  }

  _renderMain() {
    if (!this._hub) {
      return h("main", null,
        h("div", { class: "card bridge" }, this.t(this._hub === undefined ? "loading" : "reloading")));
    }
    return h("main", null, this._renderBridge(), this._renderSensors(), this._hub.sensors.length > 0 && this._renderLog());
  }

  _renderBridge() {
    const hub = this._hub;
    const status = hub.connected ? "connected" : this._busy ? "connecting" : "disconnected";
    const details = hub.device && (hub.auto ? `${hub.device} (${this.t("auto")})` : hub.device);
    const settings = "/config/integrations/integration/wyzesense";
    let problem = null;
    if (!hub.connected && !this._busy && hub.error) {
      if (hub.error === "disconnected") problem = this.t("unplugged");
      else if (hub.error.includes("No WyzeSense dongle found")) problem = this.t("no_dongle");
      else problem = this.t("open_failed", { error: hub.error });
    }
    return h("section", { class: "card" },
      h("div", { class: "bridge" },
        h("div", { class: "who" },
          h("div", { class: `badge ${hub.connected ? "ok" : "bad"}` }, icon(hub.connected ? "mdi:usb-flash-drive" : "mdi:usb-flash-drive-outline")),
          h("div", null,
            h("div", { class: "name" }, `${this.t("bridge")}: ${this.t(status).toLocaleLowerCase()}`),
            h("div", { class: "sub" }, details || ""))),
        h("div", { class: "actions" },
          h("button", { class: "btn", "data-key": "reconnect", disabled: this._busy || hub.scan.active, onclick: () => this._reconnect() },
            this.t("reconnect")),
          h("a", { class: "btn", "data-key": "settings", href: settings, onclick: (ev) => this._navigate(ev, settings) },
            this.t("settings")))),
      problem && h("div", { class: "problem", role: "alert" }, problem));
  }

  _renderSensors() {
    const all = this._hub.sensors;
    if (!all.length) {
      return h("section", { class: "card" },
        h("div", { class: "empty", style: "border:0" },
          h("h2", null, this.t("empty_title")),
          h("p", { class: "dim" }, this.t("empty_text")),
          h("button", { class: "btn main", "data-key": "first", disabled: !this._hub.connected, onclick: () => this._openScan() },
            this.t("add"))));
    }

    const filters = {
      all: () => true,
      active: (s) => s.is_on === true,
      attention: (s) => this._problems(s).length > 0,
    };
    const query = this._query.trim().toLocaleLowerCase();
    const shown = all
      .filter(filters[this._filter])
      .filter((s) => [this._name(s), s.label, this._area(s) || ""].some((v) => v.toLocaleLowerCase().includes(query)))
      .sort((a, b) =>
        this._problems(b).length - this._problems(a).length ||
        this._name(a).localeCompare(this._name(b), this._hass.language, { numeric: true }));

    return h("section", { class: "card" },
      h("div", { class: "tools" },
        h("h2", null, this.t("sensors")),
        h("div", { class: "chips" },
          Object.entries(filters).map(([id, test]) =>
            h("button", {
              class: "chip", "data-key": `f-${id}`, "aria-pressed": String(this._filter === id),
              onclick: () => { this._filter = id; this._render(); },
            }, `${this.t(`f_${id}`)} (${all.filter(test).length})`))),
        h("input", {
          type: "text", "data-key": "search", placeholder: this.t("search"), "aria-label": this.t("search"), value: this._query,
          oninput: (ev) => { this._query = ev.target.value; this._render(); },
        })),
      h("div", { class: "row head" },
        ["sensor", "area", "state", "battery", "signal", "last"].map((key) => h("div", null, this.t(key)))),
      shown.length
        ? shown.map((sensor) => this._renderRow(sensor))
        : h("div", { class: "empty dim" }, this.t("no_match")));
  }

  _renderRow(sensor) {
    const problems = this._problems(sensor);
    const stale = !this._hub.connected || problems.includes("silent");
    const area = this._area(sensor);
    return h("button", { class: "row", "data-key": sensor.mac, onclick: () => this._openEdit(sensor) },
      h("div", { class: "id" },
        h("div", { class: `badge ${sensor.is_on && !stale ? "on" : ""}` }, icon(this._icon(sensor))),
        h("div", null,
          h("div", { class: "name" }, this._name(sensor)),
          h("div", { class: "sub" }, `${this._model(sensor)} · ${sensor.label}`))),
      h("div", { class: `c-area ${area ? "" : "dim"}` }, area || this.t("no_area")),
      h("div", { class: `c-state ${stale ? "dim" : sensor.is_on ? "active" : ""}` }, this._state(sensor)),
      h("div", { class: `c-battery num ${problems.includes("low_battery") ? "warn" : ""}`, "aria-label": this.t("battery") },
        sensor.battery === null ? "–" : `${sensor.battery} %`),
      h("div", { class: "c-signal num" }, sensor.signal === null ? "–" : `${sensor.signal} dBm`),
      h("div", { class: "c-last" },
        sensor.last_seen === null
          ? h("span", { class: "dim" }, this.t("never"))
          : h("span", { class: problems.includes("silent") ? "warn" : "" },
              problems.includes("silent") ? `${this.t("silent")}: ${this._ago(sensor.last_seen)}` : this._ago(sensor.last_seen))));
  }

  _renderLog() {
    const byMac = new Map(this._hub.sensors.map((sensor) => [sensor.mac, sensor]));
    const events = this._hub.events.filter((event) => byMac.has(event.mac));
    return h("section", { class: "card" },
      h("div", { class: "tools" }, h("h2", null, this.t("activity"))),
      events.length
        ? h("ul", { class: "log", tabindex: "0", "data-key": "log", "aria-label": this.t("activity") },
            events.map((event) => {
              const sensor = byMac.get(event.mac);
              return h("li", null,
                h("time", { class: "num" }, this._clockTime(event.time)),
                h("span", { class: "name" }, this._name(sensor)),
                h("span", null, this._state(sensor, event.is_on)));
            }))
        : h("div", { class: "dim", style: "padding:0 16px 16px" }, this.t("no_activity")));
  }

  async _reconnect() {
    this._busy = true;
    this._render();
    try {
      await this._hass.callWS({ type: "wyzesense/reconnect" });
    } catch (err) {
      this._toast(this._error(err));
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _show(title, ...content) {
    this._dialog.replaceChildren(h("h2", { id: "title" }, title), ...content.filter(Boolean));
    this._dialog.setAttribute("aria-labelledby", "title");
    if (!this._dialog.open) this._dialog.showModal();
  }

  _onCancel(event) {
    if (this._saving) event.preventDefault();
  }

  _onClose() {
    clearInterval(this._scanClock);
    if (this._scanView === "searching" && this._hub?.scan.active) {
      this._hass.callWS({ type: "wyzesense/scan/stop" }).catch(() => {});
    }
    this._scanView = undefined;
    this._dialog.replaceChildren();
  }

  async _run(action, onError) {
    const controls = [...this._dialog.querySelectorAll("button, input, select")];
    this._saving = true;
    controls.forEach((el) => { el.disabled = true; });
    try {
      await action();
    } catch (err) {
      controls.forEach((el) => { el.disabled = false; });
      if (onError) onError(err);
      else this._toast(this._error(err));
    } finally {
      this._saving = false;
    }
  }

  _fields(sensor) {
    const areas = Object.values(this._hass.areas || {}).sort((a, b) => a.name.localeCompare(b.name, this._hass.language));
    const name = h("input", { type: "text", value: this._name(sensor), maxlength: "80", autofocus: true, required: true });
    const area = h("select", null,
      h("option", { value: "" }, this.t("no_area")),
      areas.map((a) => h("option", { value: a.area_id }, a.name)));
    area.value = sensor.area_id || "";
    const cls = h("select", null,
      h("option", { value: "" }, this.t("by_type")),
      CLASSES.map((c) => h("option", { value: c }, this.t(`c_${c}`))));
    cls.value = sensor.custom_class || "";

    const save = async () => {
      if (sensor.device_id) {
        await this._hass.callWS({
          type: "config/device_registry/update",
          device_id: sensor.device_id,
          ...(name.value.trim() !== this._name(sensor) && { name_by_user: name.value.trim() || null }),
          area_id: area.value || null,
        });
      }
      await this._hass.callWS({ type: "wyzesense/sensor/update", mac: sensor.mac, device_class: cls.value || null });
    };
    return {
      save,
      nodes: [
        h("label", null, this.t("name"), name),
        h("label", null, this.t("area"), area),
        h("label", null, this.t("detects"), cls),
      ],
    };
  }

  _openEdit(sensor) {
    const { nodes, save } = this._fields(sensor);
    const history = sensor.entity_id && `/history?entity_id=${encodeURIComponent(sensor.entity_id)}`;
    this._show(this.t("edit"),
      h("div", { class: "sub" }, `${this._model(sensor)} · ${sensor.label}`),
      h("form", {
        onsubmit: (ev) => {
          ev.preventDefault();
          this._run(async () => {
            await save();
            this._dialog.close();
            this._toast(this.t("saved"));
          });
        },
      },
        nodes,
        history && h("div", null, h("a", {
          href: history, style: "color:var(--primary-color)",
          onclick: (ev) => { this._dialog.close(); this._navigate(ev, history); },
        }, this.t("view"))),
        h("div", { class: "buttons" },
          h("button", { type: "button", class: "btn danger left", onclick: () => this._openRemove(sensor) }, this.t("remove")),
          h("button", { type: "button", class: "btn", onclick: () => this._dialog.close() }, this.t("cancel")),
          h("button", { type: "submit", class: "btn main" }, this.t("save")))));
  }

  _openRemove(sensor, error) {
    const remove = (force) =>
      this._run(
        async () => {
          await this._hass.callWS({ type: "wyzesense/sensor/remove", mac: sensor.mac, force });
          this._dialog.close();
          this._toast(this.t("removed"));
        },
        (err) => this._openRemove(sensor, err)
      );
    const canForce = error && ["not_connected", "delete_failed"].includes(error.code);
    this._show(this.t("remove_title", { name: this._name(sensor) }),
      h("div", { class: "body" },
        error
          ? h("p", { class: "warn", role: "alert" }, this._error(error))
          : h("p", null, this.t("remove_text")),
        canForce && h("p", null, this.t("force_text")),
        h("div", { class: "buttons" },
          h("button", { class: "btn", autofocus: true, onclick: () => this._dialog.close() }, this.t("cancel")),
          (!error || canForce) &&
            h("button", { class: "btn main danger", onclick: () => remove(Boolean(error)) }, this.t(error ? "force" : "remove")))));
  }

  async _openScan() {
    if (!this._hub.scan.active) {
      try {
        await this._hass.callWS({ type: "wyzesense/scan/start" });
      } catch (err) {
        this._toast(this._error(err));
        return;
      }
    }
    this._scanView = "searching";
    this._renderScan();
    if (!this._hub?.scan.active) this._updateScan();
  }

  _updateScan() {
    if (this._scanView !== "searching" || this._hub?.scan.active) return;
    const result = this._hub?.scan.result;
    if (this._hub && !result) return;
    const sensor = result?.status === "found" && this._hub.sensors.find((s) => s.mac === result.mac);
    if (sensor && !sensor.device_id) return;
    clearInterval(this._scanClock);
    this._scanView = "result";
    if (sensor) this._renderFound(sensor, result.known);
    else {
      const failed = !result || result.status === "error";
      this._show(this.t("scan_title"),
        h("div", { class: "body" },
          h("p", { role: "alert" }, failed ? this.t("scan_error", { error: result?.error || "" }) : this.t("scan_none")),
          h("div", { class: "buttons" },
            h("button", { class: "btn", onclick: () => this._dialog.close() }, this.t("close")),
            h("button", { class: "btn main", autofocus: true, onclick: () => this._openScan() }, this.t("retry")))));
    }
  }

  _renderScan() {
    const ends = Date.now() + Math.max(0, ((this._hub?.scan.ends ?? 0) * 1000 || Date.now() + 60000) - Date.now());
    const bar = h("progress", { max: "60" });
    const text = h("p", { class: "dim num" });
    const tick = () => {
      const left = Math.min(60, Math.max(0, Math.ceil((ends - Date.now()) / 1000)));
      bar.value = 60 - left;
      text.textContent = this.t("scan_wait", { s: left });
    };
    tick();
    clearInterval(this._scanClock);
    this._scanClock = setInterval(tick, 500);
    this._show(this.t("scan_title"),
      h("div", { class: "body" },
        h("ol", null, h("li", null, this.t("scan_1")), h("li", null, this.t("scan_2"))),
        bar, text,
        h("div", { class: "buttons" },
          h("button", { class: "btn", onclick: () => this._dialog.close() }, this.t("cancel")))));
  }

  _renderFound(sensor, known) {
    const { nodes, save } = this._fields(sensor);
    const finish = (another) =>
      this._run(async () => {
        await save();
        if (another) await this._openScan();
        else {
          this._dialog.close();
          this._toast(this.t("saved"));
        }
      });
    this._show(this.t(known ? "scan_known" : "scan_found"),
      h("div", { class: "sub" }, `${this._model(sensor)} · ${sensor.label}`),
      h("form", { onsubmit: (ev) => { ev.preventDefault(); finish(false); } },
        nodes,
        h("div", { class: "buttons" },
          h("button", { type: "button", class: "btn", onclick: () => finish(true) }, this.t("another")),
          h("button", { type: "submit", class: "btn main" }, this.t("done")))));
    this._dialog.querySelector("input").select();
  }
}

if (!customElements.get("wyzesense-panel")) customElements.define("wyzesense-panel", WyzeSensePanel);
