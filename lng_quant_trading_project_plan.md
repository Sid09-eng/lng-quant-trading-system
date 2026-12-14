# LNG Quantitative Trading & Cargo Optimisation System

## Project implementation plan for Codex

**Project scope:** Focused quantitative LNG trading system\
**Available effort:** 15--20 hours per week\
**Planning horizon:** 10 weeks, approximately 175 hours\
**Primary emphasis:** Quantitative modelling, trading economics, cargo
optimisation and risk\
**Initial data strategy:** Free/public datasets and transparent
synthetic logistics assumptions; design adapters for licensed JKM and
other commercial data later.

------------------------------------------------------------------------

## 1. Project vision

Build an end-to-end quantitative research and decision-support platform
for LNG trading. It should combine:

1.  Market price and spread forecasting.
2.  LNG destination netback and arbitrage analysis.
3.  Multi-cargo allocation optimisation.
4.  Scenario analysis and portfolio risk.
5.  A reproducible historical backtesting framework.
6.  A focused analyst dashboard.

The platform is a **research simulator and decision-support prototype**,
not a live trading system. Do not represent simulated cargo economics or
backtested returns as actual executed trades.

### Core decision questions

-   What is likely to happen to relevant gas benchmark prices and
    regional spreads?
-   Which destination offers the strongest expected cargo economics
    after costs?
-   How should multiple cargoes be assigned to destinations, vessels and
    delivery windows under constraints?
-   How sensitive are those decisions to market shocks and forecast
    uncertainty?

### Initial operating scenario

Model a hypothetical portfolio of flexible FOB LNG cargoes originating
from the US Gulf Coast, with potential destinations in Europe and
Northeast Asia.

  Parameter                 Initial assumption
  ------------------------- ------------------------------------------------
  Market regions            Europe and Northeast Asia
  Origin                    US Gulf Coast
  Cargo count               3--5 synthetic cargoes
  Illustrative cargo size   3.4 million MMBtu
  Planning horizon          30--60 days
  Forecast horizons         7, 14 and 30 days
  Shipping                  Configurable route and vessel assumptions
  Decisions                 Destination selection and portfolio allocation
  Evaluation                Chronological walk-forward simulation

These are modelling assumptions, not universal LNG contract or vessel
specifications.

------------------------------------------------------------------------

## 2. Scope and priorities

### Must-have release 1.0

-   Reproducible ingestion of at least three real data sources.
-   Data provenance, units, timestamps and publication-lag handling.
-   PostgreSQL market database and Parquet research snapshots.
-   Price/spread forecasting baselines and tree-based ML models.
-   Walk-forward validation and leakage controls.
-   Destination netback calculator with configurable cost assumptions.
-   Multi-cargo optimisation using Pyomo and a solver such as HiGHS.
-   Greedy-versus-optimised allocation comparison.
-   Monte Carlo scenario analysis and CVaR risk reporting.
-   Historical research backtest with clearly labelled simulated
    logistics.
-   Streamlit analyst dashboard, tests and technical documentation.

### Explicitly defer

-   Live trading or broker execution.
-   Claims of real-time executable arbitrage.
-   Unlicensed JKM or commercial freight data.
-   Full commercial-grade vessel scheduling.
-   Complex deep learning until simpler models establish a credible
    benchmark.
-   An LLM/RAG briefing assistant until the quantitative engine works.

### Development principle

Build the data foundation and economic calculations first. A
sophisticated dashboard or deep-learning model cannot compensate for
weak data provenance, incorrect units or unrealistic LNG economics.

------------------------------------------------------------------------

## 3. LNG market and commercial concepts to learn

The implementation should be accompanied by a concise domain
notebook/glossary covering:

-   LNG value chain: production, liquefaction, shipping, regasification
    and delivery.
-   FOB versus DES contract responsibilities.
-   Henry Hub, TTF and JKM benchmarks.
-   Currency and unit normalisation.
-   LNG cargo energy content and delivered quantity.
-   Liquefaction and feedgas commercial structures.
-   Shipping distance, voyage duration, freight, fuel, port and canal
    costs.
-   Boil-off gas and whether it is consumed, recovered or treated as
    lost energy.
-   Terminal capacity, delivery windows and vessel compatibility.
-   Netback, destination flexibility, switching costs and risk buffers.

Do not assume all FOB contracts have identical purchase, feedgas and
liquefaction charges. Make the commercial cost stack configurable and
avoid double counting.

------------------------------------------------------------------------

## 4. Data acquisition plan

### 4.1 Market prices

  ----------------------------------------------------------------------------------
  Dataset       Source                        Frequency Use           Access caveat
  ------------- --------------------- ----------------- ------------- --------------
  Henry Hub     EIA daily historical              Daily US gas        Public
  spot          series / API                            benchmark     

  Dutch TTF     ICE or another              Daily where European      Verify
                properly                      available benchmark     historical
                licensed/accessible                                   download and
                provider                                              terms

  JKM           S&P Global/Platts or        Daily where Asian LNG     Commercially
                licensed provider              licensed benchmark     restricted; do
                                                                      not fabricate

  FX rates      Public central-bank               Daily Convert EUR   Record source
                or reputable FX                         to USD        and timestamp
                source                                                
  ----------------------------------------------------------------------------------

Useful links: - EIA Henry Hub historical series:
https://www.eia.gov/dnav/ng/hist/rngwhhdD.htm - EIA Open Data API:
https://www.eia.gov/opendata/ - ICE Dutch TTF futures:
https://www.theice.com/products/27996665/Dutch-TTF-Natural-Gas-Futures -
S&P Global LNG assessments:
https://www.spglobal.com/commodityinsights/en/our-methodology/price-assessments/lng

**Data rule:** Never label a proxy as JKM. If licensed JKM data is
unavailable, use an available public LNG price series only as a clearly
named proxy, or omit the Asian benchmark from historical price
forecasting and use explicitly synthetic destination-price scenarios for
the optimisation prototype.

### 4.2 Supply and demand fundamentals

  -----------------------------------------------------------------------
  Dataset           Source            Candidate fields  Frequency
  ----------------- ----------------- ----------------- -----------------
  US LNG exports    EIA               Export volumes,   Monthly
                                      destination,      
                                      terminal          

  US dry gas        EIA               Production        Monthly
  production                                            

  US gas            EIA               Consumption by    Monthly
  consumption                         sector            

  European storage  GIE AGSI+         Inventory,        Daily
                                      working capacity, 
                                      injections,       
                                      withdrawals       

  European LNG      GIE ALSI          Terminal activity Daily where
  terminals                           and               available
                                      infrastructure    
                                      indicators        

  European pipeline ENTSOG            Physical flows    Daily
  flows             Transparency      and network data  
                    Platform                            

  Global LNG trade  GIIGNL reports    Annual trade      Annual
  context                             volumes and       
                                      structural        
                                      context           
  -----------------------------------------------------------------------

Links: - EIA: https://www.eia.gov/opendata/ - AGSI+:
https://agsi.gie.eu/ - ALSI: https://alsi.gie.eu/ - ENTSOG:
https://transparency.entsog.eu/ - GIIGNL: https://www.giignl.org/

Access to some GIE endpoints may require registration/API credentials.
Inspect current API documentation, terms and available fields before
implementation. Annual GIIGNL data is structural context, not a daily
trading signal.

### 4.3 Weather

  -----------------------------------------------------------------------
  Dataset                 Source                  Use
  ----------------------- ----------------------- -----------------------
  Historical climate      NOAA Climate Data       Regional weather and
  observations            Online / GHCN Daily     anomalies

  Historical              Open-Meteo Historical   Consistent historical
  weather/reanalysis      Weather                 weather features

  Historical forecast     Open-Meteo Previous     Reconstruct information
  vintages                Runs or another         available at forecast
                          archived forecast       origin
                          provider                
  -----------------------------------------------------------------------

Links: - NOAA Climate Data Online: https://www.ncei.noaa.gov/cdo-web/ -
GHCN Daily:
https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily -
Open-Meteo historical API: https://open-meteo.com/en/docs - Open-Meteo
previous runs: https://open-meteo.com/en/docs/previous-runs-api

Heating degree days:

`HDD_t = max(0, T_base - T_t)`

Cooling degree days:

`CDD_t = max(0, T_t - T_base)`

Use a documented base temperature (e.g. 18°C as an initial convention),
and consider demand-weighted regional aggregates. Historical realised
weather is not equivalent to a forecast that was available at the time.
Do not use future realised weather as a feature in a historical trading
simulation.

### 4.4 Shipping and logistics

Initial inputs: - US Gulf Coast export-terminal coordinates. - European
and Northeast Asian receiving-terminal coordinates. - Vessel capacity
and speed assumptions. - Route distance and voyage duration. -
Charter/freight cost assumptions. - Fuel consumption and fuel price
assumptions. - Boil-off assumptions. - Port, canal and other voyage
costs. - Terminal capacity and delivery windows.

References: - MarineTraffic: https://www.marinetraffic.com/ -
MyShipTracking: https://www.myshiptracking.com/ - GIE infrastructure:
https://www.gie.eu/ - EIA: https://www.eia.gov/

For release 1.0, use curated terminal reference data and configurable,
clearly labelled shipping assumptions. Do not imply that synthetic
freight estimates are observed historical freight quotes.

### 4.5 Data-source priority

1.  EIA Henry Hub and US fundamentals.
2.  TTF series with clear contract/benchmark definition and valid access
    rights.
3.  GIE storage and terminal data.
4.  NOAA/Open-Meteo weather.
5.  FX rates.
6.  Licensed JKM, if legitimately available.
7.  More detailed vessel and freight data, if legitimately available.

------------------------------------------------------------------------

## 5. Data architecture

### 5.1 Storage approach

-   PostgreSQL: structured market observations, assets, forecasts and
    decisions.
-   Parquet: immutable raw/bronze/silver/gold research datasets.
-   MLflow: experiment tracking and model artefacts.
-   Optional DVC: version larger datasets and reproducible data
    snapshots.

### 5.2 Logical data layers

  Layer    Contents
  -------- ------------------------------------------------------
  Raw      Original API payloads and downloaded files
  Bronze   Parsed, source-specific tables
  Silver   Cleaned, typed, unit-normalised and aligned data
  Gold     Model features, target labels and commercial metrics

Every observation should preserve source, retrieval time, publication
time (when known), observation date, unit and currency.

### 5.3 Core schema

``` sql
CREATE TABLE market_prices (
    id BIGSERIAL PRIMARY KEY,
    benchmark VARCHAR(30) NOT NULL,
    observation_date DATE NOT NULL,
    price NUMERIC(14,6) NOT NULL,
    currency VARCHAR(5) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    source VARCHAR(100) NOT NULL,
    published_at TIMESTAMPTZ,
    retrieved_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (benchmark, observation_date, source)
);

CREATE TABLE market_fundamentals (
    id BIGSERIAL PRIMARY KEY,
    region VARCHAR(50) NOT NULL,
    metric VARCHAR(80) NOT NULL,
    observation_date DATE NOT NULL,
    value NUMERIC(18,6),
    unit VARCHAR(30),
    frequency VARCHAR(20),
    source VARCHAR(100),
    published_at TIMESTAMPTZ,
    retrieved_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE weather_observations (
    id BIGSERIAL PRIMARY KEY,
    region VARCHAR(50),
    observation_date DATE NOT NULL,
    temperature_c NUMERIC(8,3),
    hdd NUMERIC(8,3),
    cdd NUMERIC(8,3),
    precipitation_mm NUMERIC(8,3),
    source VARCHAR(100)
);

CREATE TABLE terminals (
    terminal_id VARCHAR(30) PRIMARY KEY,
    terminal_name VARCHAR(120),
    country VARCHAR(80),
    region VARCHAR(50),
    terminal_type VARCHAR(20),
    latitude NUMERIC(10,6),
    longitude NUMERIC(10,6),
    capacity_mmtpa NUMERIC(12,4)
);

CREATE TABLE vessels (
    vessel_id VARCHAR(30) PRIMARY KEY,
    vessel_class VARCHAR(50),
    cargo_capacity_mmbtu NUMERIC(16,2),
    speed_knots NUMERIC(8,2),
    boiloff_rate_daily NUMERIC(8,5),
    available_from DATE,
    available_until DATE
);

CREATE TABLE price_forecasts (
    forecast_id BIGSERIAL PRIMARY KEY,
    benchmark VARCHAR(30),
    forecast_origin DATE NOT NULL,
    target_date DATE NOT NULL,
    horizon_days INTEGER,
    model_name VARCHAR(80),
    prediction NUMERIC(14,6),
    lower_bound NUMERIC(14,6),
    upper_bound NUMERIC(14,6),
    model_version VARCHAR(40)
);

CREATE TABLE cargo_allocations (
    allocation_id BIGSERIAL PRIMARY KEY,
    cargo_id VARCHAR(30),
    destination_terminal VARCHAR(30),
    expected_netback NUMERIC(18,4),
    expected_profit NUMERIC(18,4),
    voyage_days NUMERIC(8,2),
    allocation_status VARCHAR(30),
    scenario_id VARCHAR(30),
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

Additional tables to add as the implementation evolves: - `cargoes`:
origin, cargo volume, purchase terms, availability and contract
constraints. - `shipping_routes`: origin, destination, distance and
route assumptions. - `shipping_costs`: freight, fuel, port, canal and
other costs. - `forecast_features`: feature snapshots as known at
forecast origin. - `scenario_runs`: scenario assumptions and results. -
`model_experiments`: model versions, parameters, metrics and dataset
versions. - `terminal_capacity_windows`: terminal capacity by delivery
window. - `vessel_assignments`: vessel availability and voyage overlap.

### 5.4 Time and information integrity

Distinguish: - `observation_date`: period the data describes. -
`published_at`: when the source made the information available. -
`retrieved_at`: when the pipeline collected it. - `forecast_origin`:
date/time the model made its forecast.

Use only information available at the forecast origin. Monthly
observations must not be forward-filled into dates before their
publication. Preserve historical weather forecast vintages when
possible. These rules are mandatory to prevent look-ahead bias.

### 5.5 Unit normalisation

TTF is commonly quoted in EUR/MWh; Henry Hub and JKM are commonly
expressed in USD/MMBtu.

`USD_per_MMBtu = EUR_per_MWh * USD_per_EUR / 3.41214`

Record the FX source, fixing date/time, benchmark contract and unit
conversion. Do not compare raw prices before normalisation.

------------------------------------------------------------------------

## 6. Quantitative research tracks

### Track A --- Price and spread forecasting

**Primary research question:** Do supply-demand and weather features
improve out-of-sample regional spread forecasts versus
price-history-only models?

Targets: 1. TTF--Henry Hub benchmark spread (where both series are
available and consistently defined). 2. Log price returns. 3.
Price/spread volatility. 4. Optional JKM-related spreads only if valid
historical JKM data is available.

Spread:

`S_t = P_TTF,t - P_HH,t`

Forecast:

`S_hat_(t+h)` for h = 7, 14, 30 days.

Log return:

`r_(t,h) = log(P_(t+h) / P_t)`

Candidate features: - 1/3/7/14/30-day returns and lags. - Moving
averages and rolling volatility. - Benchmark spreads. - Storage
percentage and seasonal storage deviation. - US LNG exports, gas
production and consumption. - Pipeline flows. - Regional HDD/CDD and
temperature anomalies. - Calendar and seasonal indicators.

Respect each feature's true publication frequency and availability.

Experiments: \| ID \| Model \| Purpose \| \|---\|---\|---\| \| E01 \|
Last-value naive \| Baseline \| \| E02 \| Seasonal naive \| Seasonal
benchmark \| \| E03 \| ARIMA/SARIMAX \| Statistical benchmark \| \| E04
\| XGBoost \| Nonlinear tabular model \| \| E05 \| LightGBM \|
Alternative tree model \| \| E06 \| Quantile LightGBM \| Probabilistic
forecast \| \| E07 \| LSTM \| Optional deep-learning comparison \| \|
E08 \| Temporal Fusion Transformer \| Optional advanced multi-horizon
experiment \|

Start with E01--E05. Add deep learning only if history length and
evidence justify it.

Validation: - Expanding-window walk-forward validation. - Chronological
train/validation/test. - No random shuffling. - Feature availability as
of each forecast origin. - Separate results by season and volatility
regime.

Metrics: - MAE and RMSE. - Directional accuracy. - Spread forecast
error. - Quantile loss. - Prediction-interval coverage. - Stability by
year/regime.

Core hypothesis: adding fundamentals and weather improves spread
forecasting over price-history-only models.

### Track B --- Arbitrage and destination economics

For a cargo and destination `d`, define:

`Profit_d = DeliveredEnergy_d * ArrivalPrice_d - AcquisitionCost - LiquefactionCost - ShippingCost_d - RegasCost_d - OtherCost_d`

Commercial terms must be configurable. Avoid double-counting feedgas,
liquefaction or purchase costs.

Simplified sailing duration:

`VoyageDays = Distance_nm / (Speed_knots * 24)`

A simplified boil-off approximation:

`DeliveredEnergy = LoadedEnergy * (1 - daily_boiloff_rate)^voyage_days`

This is only a simplified assumption. In a more detailed model,
represent boil-off use/recovery and fuel consumption explicitly.

Shipping cost:

`ShippingCost = Charter + Fuel + Port + Canal + OtherVoyageCosts`

Destination differential:

`DeltaProfit = Profit_Asia - Profit_Europe`

A destination switch should require:

`DeltaProfit > SwitchingCost + RiskBuffer`

The engine should use expected arrival-date prices, not simply today's
spot prices. Include voyage time, uncertainty, terminal availability,
contractual restrictions, switching cost and vessel availability.

Experiments: - A01: current-price netback baseline. - A02:
forecast-price netback. - A03: forecast plus shipping economics. - A04:
forecast plus uncertainty/risk buffer. - A05: forecast plus switching
and operational constraints.

Opportunity ledger fields: - Decision date. - Cargo ID. - Forecast
origin and arrival date. - Destination alternatives. - Expected netback
and profit. - Forecast uncertainty. - Shipping and terminal
assumptions. - Selected destination. - Simulated/realised outcome. -
Forecast error and decision rationale.

### Track C --- Multi-cargo allocation optimisation

Initial synthetic planning instance: - 3--5 cargoes. - 2--4 receiving
terminals. - 2--3 vessels. - 30--60-day planning horizon. - Illustrative
3.4 million MMBtu cargoes. - Configurable delivery windows and
capacities.

Decision variable:

`x[c,d,v,t] in {0,1}`

It equals 1 if cargo `c` is assigned to destination `d`, vessel `v` and
delivery window `t`.

Expected-profit objective:

`max sum_(c,d,v,t) x[c,d,v,t] * Profit[c,d,v,t]`

Basic constraints: 1. Every cargo receives exactly one feasible
assignment. 2. Vessel capacity must accommodate the cargo. 3. A vessel
cannot be on overlapping voyages. 4. Terminal capacity must not be
exceeded in each relevant delivery window. 5. Delivery must fall within
cargo and contract windows. 6. Cargo/terminal/vessel compatibility must
hold. 7. Include route and voyage feasibility.

Use Pyomo with HiGHS initially. A minimal prototype is not the final
operational model: add time-window and overlap constraints before
claiming realistic scheduling.

Compare: - Fixed-destination baseline. - Greedy highest-netback
allocation. - Constrained MILP allocation.

Report: - Total expected profit. - Profit per MMBtu. - Cargo
utilisation. - Terminal utilisation. - Feasibility violations avoided. -
Downside risk. - Solver status and optimality gap.

### Track D --- Risk and scenario analysis

Monte Carlo: - Generate multiple future price and cost paths. - Begin
with simple calibrated processes only as a baseline. - Consider mean
reversion, regime switching or empirical residual bootstrapping if
supported by diagnostics. - Avoid assuming constant-volatility random
walks without testing.

Scenarios: - European cold winter / higher HDD. - Asian demand
increase. - US export terminal outage. - Shipping disruption / longer
voyage. - European storage tightening. - Combined supply-demand stress.

Calibrate shocks from historical events where possible; otherwise label
them hypothetical.

CVaR:

`CVaR_alpha(L) = min_eta [ eta + 1/(1-alpha) * E(max(L-eta, 0)) ]`

Start with 95% CVaR. Compare maximum expected-profit allocation with
risk-adjusted allocation.

Sensitivity variables: - Freight cost. - Boil-off. - Arrival prices. -
Acquisition cost. - Terminal availability. - Weather. - Forecast
uncertainty.

Report whether the allocation remains profitable under adverse scenarios
and which assumptions dominate the decision.

------------------------------------------------------------------------

## 7. Backtesting framework

A forecasting model is not automatically a profitable trading model.
Evaluate the complete decision process chronologically.

At each decision date: 1. Load only information available at that date.
2. Generate price and spread forecasts. 3. Calculate expected
destination netbacks. 4. Apply cargo, vessel, terminal and contract
constraints. 5. Optimise allocation. 6. Store the decision and all input
assumptions. 7. Advance time. 8. Calculate the later simulated outcome
using the defined market and logistics assumptions. 9. Evaluate strategy
performance.

Compare four strategies: 1. Fixed destination. 2. Highest current
netback. 3. ML forecast-based allocation. 4. Risk-adjusted constrained
optimisation.

Metrics: - Total simulated net profit. - Profit per MMBtu. - Forecast
MAE. - Directional accuracy. - Maximum drawdown. - 95% CVaR. -
Destination switching frequency. - Cargo and terminal utilisation. -
Solver optimality gap.

Report by year, season and market regime.

If only monthly cargo-flow data is available, do not claim to
reconstruct daily executable cargo decisions. Use a synthetic cargo
portfolio driven by historical market observations and label the results
as simulated research outcomes. Never present simulated profit as actual
trading profit.

------------------------------------------------------------------------

## 8. Experiment management

Use MLflow to record: - Experiment ID and hypothesis. - Dataset
version. - Training and validation periods. - Feature-set version. -
Model and hyperparameters. - Random seed. - Forecast metrics. - Backtest
metrics. - Model artefact. - Conclusion and limitations.

Initial experiment register:

  -----------------------------------------------------------------------
  ID                Hypothesis        Experiment        Success criterion
  ----------------- ----------------- ----------------- -----------------
  E01               Price history     ARIMA baseline    Establish
                    contains                            baseline
                    predictive                          
                    information                         

  E02               Nonlinear models  XGBoost           Beat baseline out
                    improve                             of sample
                    forecasting                         

  E03               Fundamentals add  Add supply-demand Lower
                    value             features          walk-forward
                                                        error

  E04               Weather adds      Add HDD/CDD       Incremental
                    value                               predictive value

  E05               Spread forecasts  Spread model      Better simulated
                    improve                             netback decisions
                    destination                         
                    decisions                           

  A01               Destination       Netback model     Correctly rank
                    economics matter                    alternatives

  A02               Forecasts improve Forward netbacks  Improve baseline
                    allocation                          simulated profit

  O01               MILP improves     Greedy vs MILP    Higher feasible
                    portfolio                           portfolio value
                    allocation                          

  R01               Risk adjustment   CVaR optimisation Lower downside
                    reduces tail loss                   risk

  R02               Shocks change     Stress scenarios  Quantify
                    optimal                             allocation
                    allocations                         sensitivity
  -----------------------------------------------------------------------

Maintain `research/research_log.md` with hypotheses, failed experiments,
findings and next steps.

------------------------------------------------------------------------

## 9. Technology stack

  Layer                      Recommended tools
  -------------------------- ---------------------------------
  Language                   Python
  Data manipulation          Pandas, Polars
  Database                   PostgreSQL
  Research storage           Parquet
  ML                         scikit-learn, XGBoost, LightGBM
  Statistical modelling      statsmodels
  Deep learning (optional)   PyTorch
  Explainability             SHAP
  Optimisation               Pyomo + HiGHS
  Risk                       NumPy, SciPy
  API                        FastAPI
  Dashboard                  Streamlit + Plotly
  Experiment tracking        MLflow
  Data versioning            DVC, optional
  Testing                    pytest
  Packaging                  pyproject.toml
  Deployment                 Docker / Docker Compose

Avoid adding tools merely to make the stack look impressive. A smaller,
tested stack is better.

------------------------------------------------------------------------

## 10. GitHub repository structure

``` text
lng-quant-trading-system/
├── README.md
├── LICENSE
├── pyproject.toml
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
├── config/
│   ├── data_sources.yaml
│   ├── market_config.yaml
│   ├── shipping_assumptions.yaml
│   └── model_config.yaml
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── README.md
├── notebooks/
│   ├── 01_market_exploration.ipynb
│   ├── 02_supply_demand_analysis.ipynb
│   ├── 03_price_spread_analysis.ipynb
│   ├── 04_weather_analysis.ipynb
│   ├── 05_forecasting_experiments.ipynb
│   ├── 06_arbitrage_analysis.ipynb
│   └── 07_optimisation_analysis.ipynb
├── src/lng_quant/
│   ├── ingestion/
│   │   ├── eia.py
│   │   ├── gie.py
│   │   ├── entsog.py
│   │   └── weather.py
│   ├── data/
│   │   ├── cleaning.py
│   │   ├── validation.py
│   │   ├── alignment.py
│   │   └── database.py
│   ├── features/
│   │   ├── market_features.py
│   │   ├── weather_features.py
│   │   ├── fundamentals.py
│   │   └── feature_pipeline.py
│   ├── forecasting/
│   │   ├── baselines.py
│   │   ├── arima.py
│   │   ├── xgboost_model.py
│   │   ├── lightgbm_model.py
│   │   ├── evaluation.py
│   │   └── explainability.py
│   ├── trading/
│   │   ├── netback.py
│   │   ├── arbitrage.py
│   │   ├── shipping.py
│   │   └── opportunity.py
│   ├── optimisation/
│   │   ├── allocation.py
│   │   ├── constraints.py
│   │   ├── objective.py
│   │   └── solvers.py
│   ├── risk/
│   │   ├── monte_carlo.py
│   │   ├── cvar.py
│   │   └── stress_testing.py
│   └── backtesting/
│       ├── engine.py
│       ├── portfolio.py
│       └── metrics.py
├── api/
│   ├── main.py
│   └── routes/
├── dashboard/
│   ├── app.py
│   └── pages/
├── tests/
│   ├── test_data.py
│   ├── test_features.py
│   ├── test_forecasting.py
│   ├── test_netback.py
│   ├── test_optimisation.py
│   └── test_backtesting.py
├── research/
│   ├── research_log.md
│   ├── experiment_register.csv
│   └── methodology.md
├── docs/
│   ├── architecture.md
│   ├── data_dictionary.md
│   ├── model_card.md
│   ├── assumptions.md
│   └── limitations.md
└── reports/
    ├── forecasting_report.md
    ├── arbitrage_report.md
    └── optimisation_report.md
```

Repository rules: - Never commit API keys or credentials. - Do not
commit large raw datasets. - Version data snapshots where practical. -
Keep notebooks exploratory; put reusable code in `src/`. - Pin
dependencies and document reproducibility. - Test financial formulas and
optimisation constraints. - Include source and licensing notes for every
dataset.

------------------------------------------------------------------------

## 11. Ten-week roadmap (approximately 175 hours)

  -------------------------------------------------------------------------
                   Week Focus            Main tasks        Deliverable
  --------------------- ---------------- ----------------- ----------------
                      1 Market concepts  LNG concepts,     Initial
                        and acquisition  GitHub,           ingestion and
                                         environment, EIA, market dataset
                                         TTF, GIE and      
                                         weather access    

                      2 Data engineering ETL, unit         Clean market
                        and EDA          conversion,       database and EDA
                                         timestamps,       report
                                         storage and       
                                         weather features  

                      3 Statistical      Targets, naive    Baseline
                        forecasting      baselines, ARIMA, research report
                                         walk-forward      
                                         validation        

                      4 ML forecasting   XGBoost,          Versioned
                                         LightGBM,         forecasting
                                         features, tuning, engine
                                         SHAP              

                      5 Shipping and     Terminals,        Destination
                        arbitrage        routes, voyage    economics engine
                                         time, costs and   
                                         netbacks          

                      6 Trading signals  Forecast-driven   Arbitrage
                                         netbacks,         decision engine
                                         thresholds and    
                                         opportunity       
                                         ledger            

                      7 Cargo            MILP, Pyomo,      Multi-cargo
                        optimisation     HiGHS,            optimiser
                                         terminal/vessel   
                                         constraints       

                      8 Risk and         Monte Carlo,      Risk/scenario
                        scenarios        CVaR, shocks and  engine
                                         sensitivity       

                      9 Backtesting      Integrate         Quantitative
                                         components,       performance
                                         compare           report
                                         strategies,       
                                         leakage audit     

                     10 Productisation   Streamlit, API,   Demonstrable
                                         Docker, tests and release 1.0
                                         documentation     
  -------------------------------------------------------------------------

Approximate time allocation: - Data engineering and market research: 30
hours. - Forecasting and ML: 45 hours. - Arbitrage and shipping
economics: 30 hours. - Optimisation and risk: 35 hours. - Backtesting
and productisation: 25 hours. - Documentation and testing: 10 hours.

------------------------------------------------------------------------

## 12. Visual product and dashboard design

The interface should look like a compact professional energy-market
research terminal, not a generic AI chatbot or consumer finance app.

### Product identity

-   Working name: **LNG Quant**
-   Descriptor: **Market Intelligence & Cargo Optimisation**
-   Tone: analytical, restrained, information-dense, credible.
-   Primary users: LNG market analyst, trader or quantitative
    researcher.
-   Core interaction: inspect market conditions → understand forecasts →
    compare destination economics → optimise cargo allocation →
    stress-test the decision.

### Visual direction

-   Dark navy/charcoal base for the main application shell.
-   Off-white or very light grey content surfaces for dense research
    tables if preferred.
-   Teal/green for positive economics and selected actions.
-   Muted amber for warnings and uncertain signals.
-   Red only for adverse risk or negative economics.
-   Neutral greys for secondary information.
-   Use a consistent spacing system, compact typography and clear
    alignment.
-   Avoid excessive gradients, glowing cards, decorative illustrations
    and oversized KPI cards.
-   Every chart must show units, date range, source and whether values
    are observed, forecast or simulated.

### Global application layout

**Desktop-first layout** - Left navigation rail: Market Overview,
Forecasting Lab, Arbitrage, Cargo Optimisation, Risk & Backtesting. -
Top bar: product name, selected date/as-of time, data freshness,
environment label (`RESEARCH SIMULATION`). - Main content: page title,
concise context, KPI strip, primary chart/table, supporting panels. -
Persistent provenance cues: source, last updated, data status and
assumptions.

### Page 1 --- Market Overview

Purpose: establish the current research context.

Layout: 1. Header with as-of date and data freshness. 2. Compact
benchmark cards: Henry Hub, TTF, optional JKM; each must show
currency/unit and source. 3. Main price/spread chart with selectable
benchmark and date range. 4. Fundamentals panel: European storage,
storage seasonal deviation, US LNG exports/production and pipeline flows
where available. 5. Weather panel: regional HDD/CDD and anomalies. 6.
Market notes: automatically calculated changes and data-quality
warnings.

Visual hierarchy: - Price/spread chart is the primary focal point. -
Fundamentals and weather are supporting evidence. - Never show an
unavailable benchmark as zero; show `Not available` and explain why.

### Page 2 --- Forecasting Lab

Purpose: expose model quality, not merely display a forecast number.

Layout: 1. Target selector: benchmark price, spread, return or
volatility. 2. Horizon selector: 7 / 14 / 30 days. 3. Model selector and
forecast-origin date. 4. Historical observations plus forecast line and
uncertainty band. 5. Model comparison table: naive, seasonal naive,
ARIMA, XGBoost, LightGBM. 6. Walk-forward metric cards/table: MAE, RMSE,
directional accuracy, interval coverage. 7. SHAP feature importance and
selected local explanation. 8. Model metadata: training window, data
version, features and model version.

Design rule: make uncertainty visually obvious. Do not render a point
forecast as certainty.

### Page 3 --- Arbitrage Research

Purpose: explain the economics behind a potential destination decision.

Layout: 1. Cargo selector and commercial contract assumptions. 2.
Destination comparison table: arrival price, delivered energy, shipping,
regasification, other costs, netback and expected profit. 3. Route
comparison map or schematic showing origin and destination terminals. 4.
Voyage assumptions: distance, speed, voyage days, boil-off, freight and
port/canal costs. 5. Destination differential and minimum switching
threshold. 6. Opportunity ledger with decision date, forecast origin,
arrival date, assumptions and later simulated outcome. 7. Clear warnings
for missing/licensed data and synthetic assumptions.

Design rule: show a transparent cost waterfall. A trader should be able
to understand how the netback was calculated.

### Page 4 --- Cargo Optimisation

Purpose: demonstrate portfolio-level allocation decisions.

Layout: 1. Planning horizon and scenario selector. 2. Input summary:
cargoes, vessels, terminals and constraints. 3. Cargo-to-destination
allocation matrix. 4. Timeline/Gantt-like view of vessel voyages and
delivery windows. 5. Terminal capacity utilisation by window. 6.
Objective value and solver status. 7. Comparison: fixed baseline vs
greedy vs MILP. 8. Constraint and infeasibility explanation. 9.
Exportable allocation results and assumptions.

Design rule: distinguish the optimiser's recommendation from a confirmed
operational schedule. Show solver status and any relaxed constraints.

### Page 5 --- Risk & Backtesting

Purpose: evaluate whether the decision process survives uncertainty.

Layout: 1. Strategy selector: fixed, current netback, forecast-based,
risk-adjusted. 2. Cumulative simulated portfolio profit. 3. Drawdown and
return distribution. 4. 95% CVaR and downside statistics. 5. Scenario
selector: cold winter, demand surge, export outage, shipping disruption,
storage tightening and combined stress. 6. Sensitivity/tornado chart for
freight, price, boil-off and terminal capacity. 7. Performance breakdown
by year, season and market regime. 8. Backtest integrity panel:
information cut-off, data coverage, simulated assumptions and
limitations.

Design rule: label every result `SIMULATED` unless it is genuinely
observed. Show the benchmark and baseline used for comparison.

### Chart and component conventions

-   Price chart: observed solid line; forecast dashed line; prediction
    interval shaded.
-   Spread chart: zero line and clear USD/MMBtu axis.
-   Storage chart: actual level plus seasonal range/baseline.
-   SHAP: ranked horizontal bars and local contribution plot.
-   Netback: waterfall showing selling value and each cost component.
-   Allocation: matrix plus timeline; avoid relying on a pie chart.
-   Risk: distribution/histogram, drawdown and CVaR threshold.
-   Scenario sensitivity: tornado chart with assumptions stated.

### Visual design tokens (initial proposal)

  Token              Value / rule
  ------------------ ------------------------------
  App background     `#0B1220`
  Sidebar            `#101A2B`
  Main surface       `#141F30`
  Elevated surface   `#1B293D`
  Primary text       `#E8EEF6`
  Secondary text     `#9AA9BC`
  Positive           `#25A879`
  Warning            `#D9A441`
  Negative           `#D45D5D`
  Accent             `#55A6C8`
  Border             `#29384D`
  Font               Inter or system sans-serif
  Spacing            4 / 8 / 12 / 16 / 24 / 32 px
  Radius             6--10 px; restrained

These are starting tokens, not a requirement to use every colour on
every page. Preserve accessible contrast and avoid using colour as the
only status indicator.

### Responsive behaviour

-   Desktop: full left navigation and multi-column research layouts.
-   Tablet: collapsible navigation and two-column panels.
-   Mobile: single-column cards and horizontally scrollable data tables;
    the application is primarily desktop-oriented.

### Empty, loading and error states

Design explicit states: - No licensed JKM data configured. - Source API
unavailable. - Stale data. - Missing publication timestamp. -
Insufficient history for a model. - Forecast not generated. -
Optimisation infeasible. - Solver timed out or returned a non-optimal
status. - Scenario inputs incomplete.

Never silently substitute synthetic values for missing real data.
Clearly mark synthetic demo mode.

------------------------------------------------------------------------

## 13. Codex implementation instructions

Use this document as the project specification. Implement incrementally;
do not generate the entire system in one pass.

### Working rules for Codex

1.  Inspect the repository and existing files before changing anything.
2.  Create or update `docs/implementation_plan.md` and keep it aligned
    with this specification.
3.  Start with Week 1 only.
4.  Propose a small implementation plan before editing.
5.  Implement one vertical slice at a time.
6.  Add tests with each module.
7.  Run tests and report actual results; do not claim tests passed if
    they were not run.
8.  Do not fabricate data, credentials, API responses, benchmark history
    or performance metrics.
9.  Use `.env.example`; never hard-code secrets.
10. Keep all data-source assumptions and licensing notes documented.
11. Prefer typed, modular, testable Python.
12. Ask before adding paid services or dependencies that materially
    change project scope.

### First Codex task

**Build the Week 1 data foundation only.**

Expected tasks: - Inspect repository. - Propose project setup. - Create
`pyproject.toml`, `.gitignore`, `.env.example` and initial package
structure. - Implement EIA Henry Hub ingestion with configurable API key
and date range. - Store raw response and a normalised Parquet output. -
Add data validation for dates, numeric prices, currency, unit and
duplicate observations. - Add unit tests using small synthetic fixtures
(never pretend fixtures are real market data). - Document exact setup
and execution commands. - Do not implement forecasting, arbitrage,
optimisation or dashboard yet.

Week 1 acceptance criteria: - Fresh environment setup documented. -
Ingestion can run with configured credentials or documented public
access method. - Raw response is preserved. - Normalised output has a
clear schema. - Duplicate, missing and malformed records are handled
explicitly. - Tests run and their results are reported. - No secrets or
large datasets are committed.

------------------------------------------------------------------------

## 14. Release 1.0 acceptance checklist

-   [ ] Automated ingestion of at least three real data sources.
-   [ ] Documented benchmark units, timestamps and publication lags.
-   [ ] PostgreSQL market database and reproducible feature pipeline.
-   [ ] At least three forecasting baselines and two ML models.
-   [ ] Walk-forward validation with no look-ahead leakage.
-   [ ] SHAP-based model interpretation.
-   [ ] Working shipping and destination netback calculator.
-   [ ] Multi-cargo constrained optimisation using Pyomo.
-   [ ] Greedy versus MILP performance comparison.
-   [ ] Monte Carlo and CVaR risk analysis.
-   [ ] Historical backtesting with explicitly simulated assumptions.
-   [ ] Interactive dashboard, tests and technical documentation.

## 15. CV positioning --- only after implementation and measurement

**LNG Trade Intelligence & Cargo Optimisation Platform \| Python,
Machine Learning, Optimisation, SQL**

Potential CV bullets, to be revised to match what is actually completed:

-   Developed an LNG market intelligence platform integrating
    supply-demand fundamentals, commodity prices, storage inventories
    and weather data for market analysis.
-   Built and evaluated XGBoost/LightGBM forecasting models for natural
    gas price movements and regional spreads using chronological
    validation and explainability.
-   Implemented destination netback analysis incorporating forecast
    arrival prices, shipping economics and destination-specific costs.
-   Formulated a constrained multi-cargo allocation model using
    mixed-integer optimisation, with vessel, terminal and
    delivery-window constraints.
-   Built scenario simulations and risk analysis using Monte Carlo
    methods and CVaR to evaluate allocation robustness.

Only add performance improvements, number of opportunities or simulated
profit figures after they have been measured, reproduced and clearly
labelled as simulated where appropriate.

------------------------------------------------------------------------

## 16. Key risks and safeguards

1.  **Data licensing:** TTF, JKM and freight data may be restricted.
    Verify rights before downloading or redistributing.
2.  **Benchmark comparability:** record contract definitions,
    currencies, units and delivery periods.
3.  **Look-ahead bias:** use publication timestamps and historical
    forecast vintages.
4.  **Frequency mismatch:** do not treat monthly fundamentals as newly
    observed daily information.
5.  **Commercial model simplification:** make FOB/DES and cost-stack
    assumptions explicit.
6.  **Boil-off treatment:** model fuel use/recovery where relevant; do
    not automatically treat all boil-off as lost cargo.
7.  **Synthetic logistics:** label all assumptions and scenario outputs.
8.  **Optimisation realism:** include time-window, vessel overlap,
    terminal and contract constraints before making operational claims.
9.  **Backtest interpretation:** simulated outcomes are not actual
    executed trading performance.
10. **Model complexity:** only add deep learning if it improves
    out-of-sample results and is supported by sufficient data.

------------------------------------------------------------------------

## 17. Reference links

-   EIA Open Data: https://www.eia.gov/opendata/
-   EIA Henry Hub history: https://www.eia.gov/dnav/ng/hist/rngwhhdD.htm
-   ICE Dutch TTF:
    https://www.theice.com/products/27996665/Dutch-TTF-Natural-Gas-Futures
-   S&P Global LNG assessments:
    https://www.spglobal.com/commodityinsights/en/our-methodology/price-assessments/lng
-   GIE AGSI+: https://agsi.gie.eu/
-   GIE ALSI: https://alsi.gie.eu/
-   ENTSOG: https://transparency.entsog.eu/
-   GIIGNL: https://www.giignl.org/
-   NOAA Climate Data: https://www.ncei.noaa.gov/cdo-web/
-   GHCN Daily:
    https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily
-   Open-Meteo: https://open-meteo.com/en/docs
-   Pyomo: https://pyomo.readthedocs.io/
-   HiGHS: https://highs.dev/
-   MLflow: https://mlflow.org/docs/latest/index.html
-   DVC: https://dvc.org/doc
-   pytest: https://docs.pytest.org/
-   Streamlit: https://docs.streamlit.io/
-   FastAPI: https://fastapi.tiangolo.com/
-   Plotly: https://plotly.com/python/

------------------------------------------------------------------------

**End state:** a reproducible quantitative LNG research system that
demonstrates market data engineering, forecasting, commodity trading
economics, mathematical optimisation, risk analysis and the ability to
turn quantitative outputs into a usable analyst interface.
