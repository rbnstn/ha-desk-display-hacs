"""Diagnostic confirmation timestamp remains visible during outages."""
from homeassistant.components.sensor import SensorEntity,SensorDeviceClass,SensorStateClass
from homeassistant.const import EntityCategory
from .entity import DeskDisplayEntity
from .const import DOMAIN

async def async_setup_entry(hass,entry,async_add_entities):
    coordinator=hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ConfirmedAt(coordinator),ResetReason(coordinator),
        *[HealthCounter(coordinator,*item) for item in HEALTH_COUNTERS]])

RESET_REASONS={1:'Netzstart',2:'Reset-Taste',3:'Software-Neustart',4:'Absturz',5:'Interrupt-Watchdog',
    6:'Task-Watchdog',7:'Watchdog',8:'Deep Sleep',9:'Unterspannung (Brownout)',10:'SDIO'}
# (key in /api/info, name) - firmware 0.10.0 persists these across reboots.
HEALTH_COUNTERS=(('boots','Neustarts gesamt'),('watchdog_resets','Watchdog-Neustarts'),
    ('brownouts','Unterspannungs-Neustarts'),('panics','Abstürze'),
    ('silence_restarts','Neustarts nach Funkstille'),('wifi_disconnects','WLAN-Trennungen seit Start'))

class ConfirmedAt(DeskDisplayEntity,SensorEntity):
    _attr_name='Letzte Datenbestätigung'
    _attr_device_class=SensorDeviceClass.TIMESTAMP
    _attr_entity_category=EntityCategory.DIAGNOSTIC
    def __init__(self,coordinator):
        super().__init__(coordinator);self._attr_unique_id=f'{coordinator.entry.unique_id}_confirmed_at'
    @property
    def available(self):return True
    @property
    def native_value(self):return getattr(self.coordinator,'last_confirmed_time',None)


class ResetReason(DeskDisplayEntity,SensorEntity):
    _attr_name='Grund des letzten Neustarts'
    _attr_entity_category=EntityCategory.DIAGNOSTIC
    def __init__(self,coordinator):
        super().__init__(coordinator);self._attr_unique_id=f'{coordinator.entry.unique_id}_reset_reason'
    @property
    def available(self):return isinstance((self.coordinator.data or {}).get('reset_reason'),int)
    @property
    def native_value(self):
        code=(self.coordinator.data or {}).get('reset_reason')
        return RESET_REASONS.get(code,f'Unbekannt ({code})') if isinstance(code,int) else None

class HealthCounter(DeskDisplayEntity,SensorEntity):
    _attr_entity_category=EntityCategory.DIAGNOSTIC
    _attr_state_class=SensorStateClass.TOTAL_INCREASING
    def __init__(self,coordinator,key,name):
        super().__init__(coordinator);self._key=key;self._attr_name=name
        self._attr_unique_id=f'{coordinator.entry.unique_id}_{key}'
    @property
    def available(self):return isinstance((self.coordinator.data or {}).get(self._key),int)
    @property
    def native_value(self):return (self.coordinator.data or {}).get(self._key)
