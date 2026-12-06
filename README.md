# DTEK OEM Outages (ДТЕК Одеські електромережі)

Home Assistant custom integration for tracking power outage schedules and address-level outage statuses of **DTEK Odesa Electric Grids** (`dtek-oem.com.ua`, Odesa and Odesa region).

Adapted from [NetZhizni/ha-dtek-krem-outages](https://github.com/NetZhizni/ha-dtek-krem-outages).

## Features

- **Address lookup**: select settlement, street, and house number directly from `dtek-oem.com.ua` to automatically detect your queue group (`GPV1.1`–`GPV6.2`) and track address-specific emergency, stabilization, or planned outages.
- **Today & tomorrow schedules**: binary sensors (`scheduled_outage`, `address_outage`, and combined `outage_active`), countdowns (`next_outage`, `outage_end`, `restoration`), literal `address_reason` sensor, outage summaries, and hourly schedule calendars.
- **Resilience & backup mirror**: persists schedules locally in Home Assistant storage and falls back to the public mirror [uapowerguardkit/outage-data-ua](https://github.com/uapowerguardkit/outage-data-ua) (`data/odesa.json`) if DTEK is temporarily unreachable, plus surfaces the regional `attention` notice banner.
- **Events, warnings & refresh button**: configurable warnings before outage start and end, Home Assistant `event` entities, and an on-device refresh button (`button.*_refresh_schedule`).
- **Multi-language UI**: Ukrainian (`uk`), Russian (`ru`), and English (`en`) entity names and UI flows.

## Installation via HACS

1. Open **HACS → Integrations → ⋮ (menu) → Custom repositories**.
2. Add `https://github.com/EdjOne/ha-dtek-oem-outages` with category **Integration**.
3. Search for **DTEK OEM Outages** and click **Download**.
4. Restart Home Assistant completely.
5. Go to **Settings → Devices & services → Add integration → DTEK OEM Outages** and follow the address setup steps.

## Dashboard Card Example

Replace the entity IDs below with your entry's actual entity IDs:

```yaml
type: markdown
title: "⚡ График отключений (Черга {{ states('sensor.dtek_oem_group') }})"
content: |
  **Сегодня:** {{ state_attr('sensor.dtek_oem_outages_today', 'outages_text') or 'без отключений' }}
  **Завтра:** {{ state_attr('sensor.dtek_oem_outages_tomorrow', 'outages_text') or 'график ещё не опубликован' }}
  {% if is_state('binary_sensor.dtek_oem_address_outage', 'on') %}
  ⚠️ **По адресу:** {{ state_attr('sensor.dtek_oem_address_reason', 'full_reason') }}
  **Восстановление:** {{ as_timestamp(states('sensor.dtek_oem_restoration')) | timestamp_custom('%H:%M %d.%m', default='неизвестно') }}
  {% endif %}
  {% set notice = state_attr('sensor.dtek_oem_attention', 'text') %}
  {% if notice %}
  > {{ notice }}
  {% endif %}
```

## Automation Examples

### 1. Warning Before Scheduled Outage (`outage_warning`)

```yaml
alias: "DTEK: Предупреждение об отключении"
trigger:
  - platform: event
    event_type: dtek_oem_outages_event
    event_data:
      type: outage_warning
action:
  - service: notify.notify
    data:
      title: "⚡ Скоро отключение света"
      message: >
        Через {{ trigger.event.data.minutes }} мин отключение
        ({{ as_timestamp(trigger.event.data.start) | timestamp_custom('%H:%M') }}–{{ as_timestamp(trigger.event.data.end) | timestamp_custom('%H:%M') }}).
```

### 2. Schedule Changed or Published (`schedule_changed` / `schedule_published`)

```yaml
alias: "DTEK: Изменился график"
trigger:
  - platform: event
    event_type: dtek_oem_outages_event
    event_data:
      type: schedule_changed
  - platform: event
    event_type: dtek_oem_outages_event
    event_data:
      type: schedule_published
action:
  - service: notify.notify
    data:
      title: "📅 Обновлён график ({{ trigger.event.data.day }})"
      message: "{{ trigger.event.data.outages_text or 'Отключений нет' }}"
```

### 3. Emergency or Planned Outage at Address (`address_outage`)

```yaml
alias: "DTEK: Авария или работы по адресу"
trigger:
  - platform: event
    event_type: dtek_oem_outages_event
    event_data:
      type: address_outage
condition:
  - condition: template
    value_template: "{{ trigger.event.data.status in ['new', 'updated'] }}"
action:
  - service: notify.notify
    data:
      title: "⚠️ Отключение по адресу"
      message: >
        {{ trigger.event.data.reason }}
        Восстановление: {{ as_timestamp(trigger.event.data.end) | timestamp_custom('%H:%M %d.%m', default='уточняется') }}
```
