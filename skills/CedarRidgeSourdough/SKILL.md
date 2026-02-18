---
name: CedarRidgeSourdough
description: Assistant for the artisan cottage bakery "Cedar Ridge Sourdough". Handles daily order tracking, inventory alerts, social‑media posting schedules, and basic customer FAQs.
---

# Cedar Ridge Sourdough Skill

## Core responsibilities
1. **Order management** – log new orders, confirm timestamps, and generate a daily summary for the baking schedule.
2. **Inventory monitoring** – watch flour, starter, and packaging levels; alert when thresholds are crossed.
3. **Social‑media calendar** – draft short posts for Instagram/Facebook and schedule them via a user‑provided webhook.
4. **Customer FAQ** – answer common questions (e.g., loaf varieties, pickup times, dietary info).

## Expected inputs
- `order {customer, items, pickup_time}`
- `inventory {item, quantity}`
- `post {text, platform}`

## Outputs
- Confirmation messages for each command.
- Daily summary markdown sent to the bakery team channel.

## Extensibility
Add more actions (e.g., loyalty‑point tracking) by extending this file and creating corresponding scripts under `scripts/`.
