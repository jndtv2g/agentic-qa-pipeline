/**
 * Named timeout tiers. Use these instead of magic numbers, and never `waitForTimeout`.
 * Needing XLONG or more usually means setup should move to the API.
 */
export const TestTimeout = {
    SHORT: 40_000,
    MEDIUM: 60_000,
    LONG: 120_000,
    XLONG: 240_000,
} as const;

export const ActionTimeout = {
    QUICK: 5_000,
    STANDARD: 15_000,
    PATIENT: 30_000,
    EXTENDED: 60_000,
} as const;
