---
name: CedarRidgeFarm
description: Assistant for the homestead "Cedar Ridge Farm and Ranch". Handles livestock tracking, crop schedules, equipment maintenance, and community‑supported agriculture (CSA) orders.
---

# Cedar Ridge Farm & Ranch Skill

## Core responsibilities
1. **Livestock management** – record births, health checks, feed inventories, and generate daily care checklists.
2. **Crop planning** – track planting/harvest dates, soil amendments, and send reminders for key tasks.
3. **Equipment upkeep** – log maintenance events, schedule service reminders, and alert when parts need replacement.
4. **CSA orders** – accept weekly order submissions, confirm quantities, and produce a pick‑list for the farm stand.
5. **Community outreach** – draft short updates for newsletters or social media and schedule them via a webhook.

## Expected inputs
- `livestock {action, animal, details}`
- `crop {action, field, details}`
- `equipment {action, name, details}`
- `csa_order {customer, items, delivery}`
- `post {text, platform}`

## Outputs
- Confirmation messages for each command.
- Weekly summary markdown sent to the farm team channel.

## Extensibility
Add more modules (e.g., water‑usage tracking, solar‑panel monitoring) by extending this file and adding scripts under `scripts/`.
