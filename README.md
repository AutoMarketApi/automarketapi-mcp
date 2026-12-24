# AutoMarketAPI MCP Server (`automarketapi-mcp`)

[![MCP Protocol](https://img.shields.io/badge/MCP-Streamable%20HTTP%20%2B%20stdio-111827?style=flat-square)](https://modelcontextprotocol.io/)
[![Active Vehicles](https://img.shields.io/badge/Active%20Vehicles-8M%2B%20Verified-059669?style=flat-square)](https://automarketapi.com)
[![Coverage](https://img.shields.io/badge/Coverage-21%20Countries%20%7C%2028%20Portals-2563EB?style=flat-square)](https://automarketapi.com/docs)
[![Currencies](https://img.shields.io/badge/Currencies-11%20Normalized-7C3AED?style=flat-square)](https://automarketapi.com/docs)
[![Python](https://img.shields.io/badge/Python-3.9%2B%20(Zero%20Deps)-3776AB?style=flat-square)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B?style=flat-square)](LICENSE)

**Official Model Context Protocol (MCP) Server for [AutoMarketAPI](https://automarketapi.com).**  
Give **Claude Desktop**, **Cursor**, **Windsurf**, **ChatGPT**, **n8n**, and custom AI agents direct, real-time access to **8M+ active verified used and new vehicle listings** across **21 countries**, **28 automotive portals**, and **11 currencies** — with sub-10ms filtering, multi-portal deduplication (`sources[]` & `source_urls{}`), dual pricing (`price_eur` + native `price_original`), EV/PHEV battery specs, and GDPR-safe seller masking.

---

## Hosted Streamable HTTP Endpoint (Zero Install)

Connect directly to the hosted AutoMarketAPI MCP server over HTTPS — no local runtime required:

- **Primary Endpoint:** `https://api.automarketapi.com/mcp`
- **Aliases:** `https://api.automarketapi.com/api/v1/mcp` · `https://api.automarketapi.com/v1/mcp`
- **Transport:** MCP Streamable HTTP (`2025-03-26`)
- **Authentication:** `X-API-Key: ama_live_YOUR_API_KEY` or `Authorization: Bearer ama_live_YOUR_API_KEY`

> **Get your free API key:** Start a **7-day free trial (2,000 requests, no credit card required)** at **[automarketapi.com](https://automarketapi.com)**.

---

## Client Setup (Claude, Cursor, Windsurf, ChatGPT, n8n)

### 1. Claude Desktop

Add AutoMarketAPI as a remote connector in Claude Desktop (Settings -> Connectors -> Add Custom Connector) using `https://api.automarketapi.com/mcp`, or configure `claude_desktop_config.json` with the local stdio bridge (see [Local Stdio Bridge](#local-stdio-bridge-zero-dependency) below):

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

### 2. Cursor

Add to `.cursor/mcp.json` in your project or `~/.cursor/mcp.json` globally:

```json
{
  "mcpServers": {
    "automarketapi": {
      "url": "https://api.automarketapi.com/mcp",
      "headers": {
        "X-API-Key": "ama_live_YOUR_API_KEY"
      }
    }
  }
}
```

### 3. Windsurf

Add to `~/.codeium/windsurf/mcp_config.json`:

```json
{
  "mcpServers": {
    "automarketapi": {
      "serverUrl": "https://api.automarketapi.com/mcp",
      "headers": {
        "X-API-Key": "ama_live_YOUR_API_KEY"
      }
    }
  }
}
```

### 4. ChatGPT (Connectors / Developer Mode)

1. Open **ChatGPT -> Settings -> Connectors** (Developer Mode enabled).
2. Click **Create Connector** and enter:
   - **MCP Server URL:** `https://api.automarketapi.com/mcp`
   - **Authentication:** Custom Header `X-API-Key: ama_live_YOUR_API_KEY` (or Bearer Token `ama_live_YOUR_API_KEY`).
3. Save and enable the connector in your chat session to invoke `search_vehicles`, `get_vehicle_details`, `list_markets`, and `check_api_usage`.

### 5. n8n (MCP Client Tool Node)

1. Add an **MCP Client Tool** node to your AI Agent workflow in **n8n**.
2. Set **SSE / Streamable HTTP Endpoint** to `https://api.automarketapi.com/mcp`.
3. Set **Authentication** to **Header Auth**:
   - Name: `X-API-Key`
   - Value: `ama_live_YOUR_API_KEY`

---

## Local Stdio Bridge (Zero-Dependency)

If your MCP host only supports local `stdio` servers, this repository includes a pure-Python (`3.9+`) zero-dependency stdio-to-Streamable-HTTP bridge (`automarketapi_mcp`). It reads newline-delimited JSON-RPC 2.0 from `stdin` and forwards every call to `https://api.automarketapi.com/mcp`.

### Install

```bash
pip install git+https://github.com/AutoMarketApi/automarketapi-mcp.git
```

Or clone locally:

```bash
git clone https://github.com/AutoMarketApi/automarketapi-mcp.git
cd automarketapi-mcp
pip install -e .
```

### Configure a Stdio MCP Client

```json
{
  "mcpServers": {
    "automarketapi": {
      "command": "python",
      "args": ["-m", "automarketapi_mcp"],
      "env": {
        "AUTOMARKET_API_KEY": "ama_live_YOUR_API_KEY"
      }
    }
  }
}
```

You can also invoke the installed console script directly:

```bash
export AUTOMARKET_API_KEY="ama_live_YOUR_API_KEY"
automarketapi-mcp
```

### Verify Your Connection

Run the included verification script to test `initialize`, `notifications/initialized`, `tools/list`, and live `list_markets` / `search_vehicles` tool calls:

```bash
export AUTOMARKET_API_KEY="ama_live_YOUR_API_KEY"
python examples/verify_mcp.py
```

---

## MCP Tools Reference

The AutoMarketAPI MCP server exposes **4 structured tools**:

| Tool | Purpose | Auth Required |
| :--- | :--- | :--- |
| `search_vehicles` | Search 8M+ live normalized vehicles with 24 rich filters across 21 countries & 28 portals | Yes |
| `get_vehicle_details` | Fetch full dossier for a listing ID (`images[]`, `equipment[]`, `power_kw`, `doors`, `description`) | Yes |
| `list_markets` | List all 21 supported countries, 11 currencies, and 28 portals with live active counts | Yes |
| `check_api_usage` | Inspect your active plan tier, monthly quota, requests used, and remaining requests | Yes |

### `search_vehicles` Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `make` | `string` | Vehicle manufacturer, e.g. `"Porsche"`, `"BMW"`, `"Mercedes-Benz"`, `"Volkswagen"` |
| `model` | `string` | Vehicle model, e.g. `"911"`, `"Taycan"`, `"Golf"`, `"330"` |
| `country` | `string` | 2-letter ISO country code: `DE, US, CA, JP, GB, IT, NL, CH, ES, PL, SE, AT, BE, CZ, FR, FI, DK, NO, PT, RO, SK` |
| `city` | `string` | Seller city filter (case-insensitive prefix match, e.g. `"Berlin"`, `"Milan"`, `"Tokyo"`, `"Toronto"`) |
| `source` | `string` | Portal slug filter, e.g. `"mobile.de"`, `"autoscout"`, `"autotrader_uk"`, `"cars_com"`, `"otomoto"` |
| `q` | `string` | Free-text trim or variant query, e.g. `"GT3"`, `"E-Hybrid"`, `"Touring"`, `"Maxi"` |
| `min_year` | `integer` | Minimum first registration / model year (e.g. `2020`) |
| `max_year` | `integer` | Maximum first registration / model year (e.g. `2026`) |
| `min_price` | `integer` | Minimum price in EUR |
| `max_price` | `integer` | Maximum price in EUR |
| `max_km` | `integer` | Maximum odometer mileage in km |
| `fuel` | `string` | Fuel type: `"Petrol"`, `"Diesel"`, `"Electric"`, `"Hybrid"`, `"Plug-in Hybrid"` |
| `transmission` | `string` | Transmission: `"Automatic"` or `"Manual"` |
| `min_power_hp` | `integer` | Minimum engine output in HP |
| `max_power_hp` | `integer` | Maximum engine output in HP |
| `min_seats` | `integer` | Minimum number of seats (`1`–`20`) |
| `min_battery_kwh` | `number` | Minimum EV/PHEV battery capacity in kWh |
| `max_co2` | `integer` | Maximum CO2 emissions in g/km |
| `accident_free` | `boolean` | Filter for accident-free vehicles (`true` / `false`) |
| `seller_type` | `string` | `"dealer"` or `"private"` |
| `currency` | `string` | Native currency code (`EUR, USD, CAD, JPY, GBP, CHF, PLN, CZK, SEK, NOK, DKK`) |
| `sort_by` | `string` | `"newest"`, `"price_asc"`, `"price_desc"`, `"mileage_asc"`, `"year_desc"` |
| `page` | `integer` | 1-based page index (default `1`) |
| `limit` | `integer` | Results per page (`1`–`60`, default `10`) |

### `get_vehicle_details` Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `car_id` | `string` | Yes | Unique AutoMarketAPI listing ID (e.g. `"mc_b969d0daa3c2"`, `"atuk_..."`, `"carscom_..."`) |

### `list_markets` & `check_api_usage`

Each tool takes an empty argument object `{}` and returns live JSON telemetry.

---

## Global Coverage: 21 Countries, 28 Portals, 11 Currencies

| ISO | Country | Currency | Covered Portals |
| :--- | :--- | :--- | :--- |
| `US` | United States | `USD` | `cars_com`, `mobile.de` |
| `DE` | Germany | `EUR` | `mobile.de`, `autoscout`, `autohus.de` |
| `GB` | United Kingdom | `GBP` | `autotrader_uk`, `mobile.de` |
| `JP` | Japan | `JPY` | `carsensor_jp`, `mobile.de` |
| `IT` | Italy | `EUR` | `autoscout`, `mobile.de` |
| `CA` | Canada | `CAD` | `autotrader_ca`, `mobile.de` |
| `ES` | Spain | `EUR` | `autoscout`, `coches_es`, `mobile.de` |
| `CH` | Switzerland | `CHF` | `autoscout`, `autolina`, `mobile.de` |
| `PL` | Poland | `PLN` | `otomoto`, `mobile.de` |
| `NL` | Netherlands | `EUR` | `autoscout`, `mobile.de` |
| `SE` | Sweden | `SEK` | `blocket`, `bytbil`, `bilweb`, `mobile.de` |
| `AT` | Austria | `EUR` | `willhaben_at`, `autoscout`, `mobile.de` |
| `NO` | Norway | `NOK` | `finn`, `drive`, `autodb`, `bilia`, `mobile.de` |
| `FI` | Finland | `EUR` | `nettiauto`, `autotalli`, `saka`, `mobile.de` |
| `BE` | Belgium | `EUR` | `autoscout`, `mobile.de` |
| `FR` | France | `EUR` | `autoscout`, `mobile.de` |
| `CZ` | Czechia | `CZK` | `sauto_cz`, `mobile.de` |
| `DK` | Denmark | `DKK` | `bilbasen`, `bilhandel`, `dba`, `mobile.de` |
| `SK` | Slovakia | `EUR` | `autobazar_sk`, `mobile.de` |
| `PT` | Portugal | `EUR` | `standvirtual_pt`, `mobile.de` |
| `RO` | Romania | `EUR` | `autovit_ro`, `mobile.de` |

---

## Example Natural-Language Prompts & Output Structure

Once connected in Claude, Cursor, Windsurf, ChatGPT, or n8n, ask questions in plain English:

- *"Find accident-free 2022+ Porsche Taycan listings in Germany under €70,000 with at least a 79 kWh battery, sorted by lowest mileage."*
- *"Compare median prices for a 2021 Audi A4 Avant 2.0 TDI across Germany, Austria, and the Netherlands."*
- *"Show me dealer-only Toyota Land Cruiser listings in Japan (`JP`) and pull full equipment details for the lowest-mileage vehicle."*
- *"Find cross-listed EVs in Norway (`NO`) with under 40,000 km and show all portal URLs where each car is listed."*
- *"Check my remaining AutoMarketAPI quota for this month."*

### Sample `search_vehicles` JSON Payload

Every normalized listing includes dual pricing (`price_eur` + native `price_original` & `currency`), enriched technical fields, and multi-portal deduplication (`sources[]` and `source_urls{}`):

```json
{
  "total_found": 42,
  "total_exact": true,
  "has_more": true,
  "page": 1,
  "total_pages": 5,
  "limit": 10,
  "latency_ms": 6.4,
  "cars": [
    {
      "id": "nd_finn_391204812",
      "source_site": "finn",
      "seller_country": "NO",
      "seller_city": "Oslo",
      "seller_zip": "0150",
      "seller_name": "Nordic EV Auto AS",
      "seller_type": "dealer",
      "make": "Porsche",
      "model": "Taycan",
      "model_group": "Taycan",
      "version": "4S Performance Battery Plus",
      "price_eur": 58900,
      "price_original": 689000,
      "currency": "NOK",
      "previous_price_eur": 61200,
      "mileage_km": 31400,
      "reg_year": 2022,
      "reg_month": 5,
      "first_registration": "05/2022",
      "fuel_raw": "Electric",
      "transmission_raw": "Automatic",
      "body_type_raw": "Sedan",
      "drive_type": "AWD",
      "seats": 4,
      "power_hp": 571,
      "co2_g_km": 0,
      "co2_standard": "WLTP",
      "battery_capacity_kwh": 93.4,
      "charging_capacity_kw": 270.0,
      "accident_free": 1,
      "vat_deductible": 0,
      "url": "https://www.finn.no/...",
      "sources": [
        "finn",
        "drive"
      ],
      "source_urls": {
        "finn": "https://www.finn.no/...",
        "drive": "https://drive.no/..."
      },
      "last_verified_at": "2026-12-24T18:10:00+00:00"
    }
  ]
}
```

> Private seller listings (`seller_type: "private"`) automatically mask personal names (`seller_name: "Private"`) for GDPR compliance.

---

## Pricing & Free Trial

| Plan | Monthly Price | Request Quota | Rate Limit |
| :--- | :--- | :--- | :--- |
| **Free 7-Day Trial** | €0 (no card required) | 2,000 requests | `1 req/s` |
| **Starter** | €49 / mo | 10,000 requests / mo | `10 req/s` |
| **Pro** | €149 / mo | 60,000 requests / mo | `30 req/s` |
| **Enterprise** | €499 / mo | 300,000 requests / mo | `100 req/s` |

Start immediately at **[automarketapi.com](https://automarketapi.com)** or view full plans at **[automarketapi.com/pricing](https://automarketapi.com/pricing)**.

---

## Official SDKs & Links

- **Python SDK:** [`AutoMarketApi/automarketapi-python`](https://github.com/AutoMarketApi/automarketapi-python)
- **JavaScript / TypeScript SDK:** [`AutoMarketApi/automarketapi-js`](https://github.com/AutoMarketApi/automarketapi-js)
- **Developer Documentation:** [automarketapi.com/docs](https://automarketapi.com/docs)
- **Interactive OpenAPI / Swagger UI:** [api.automarketapi.com/docs](https://api.automarketapi.com/docs)
- **Support:** [support@automarketapi.com](mailto:support@automarketapi.com)

---

## License

MIT — see [LICENSE](LICENSE).
