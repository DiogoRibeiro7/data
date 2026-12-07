# Transmission Entry Capacity (TEC) register, NESO

The National Energy System Operator publishes the list of projects that hold Transmission Entry Capacity contracts:
generators and storage connected or contracted to connect to the transmission system in Great Britain, and large
embedded projects that use it.

- Source: [NESO data portal, TEC register](https://www.neso.energy/data-portal/transmission-entry-capacity-tec-register).
- Fields: project name, customer, connection site, stage, MW connected, MW increase or decrease, cumulative capacity, the
  date each stage takes effect, project status, agreement type, transmission owner, plant type, project ID and number,
  and Gate (from 21 November 2025, under connections reform).

## Why a stored copy

NESO replaces the file twice a week under the same resource and keeps no earlier versions, and projects that leave the
queue leave the file. A consumer that needs the register as it stood on a given day reads a copy stored in this
registry: `datasets/neso-tec-register-2026-12-04/`, the file of 4 December 2026.

## Rights

NESO Open Data Licence v1.0, based on the Open Government Licence v3.0. Attribution statement: "Supported by National
Energy SO Open Data".

## Consumer contracts

- `Medium-Blog/queue-competing-risks`: the GB transmission queue on 4 December 2026, as context.
