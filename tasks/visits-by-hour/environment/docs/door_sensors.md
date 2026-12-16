# Door sensors

Each shop has one sensor above the entrance. It counts people who come in, not
people who leave.

| Column | Meaning |
|---|---|
| `event_id` | number of the event, unique in one export |
| `shop` | the town the shop is in |
| `entered_at` | when the visitor came in |

The sensors take their time from the network and run on UTC. The battery lasts
about two years.
