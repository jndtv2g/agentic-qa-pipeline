/**
 * Environment helpers. The suite refuses to start against a production host.
 * Production hosts come from PROD_HOSTS (comma separated), mirroring
 * `production.hosts` in qa-pipeline.config.yaml.
 */
export function baseUrl(): string {
    return process.env.APP_BASE_URL ?? "about:blank";
}

export function assertNotProduction(url: string): void {
    if (url === "about:blank") {
        return;
    }
    const host = new URL(url).host;
    const prodHosts = (process.env.PROD_HOSTS ?? "")
        .split(",")
        .map((h) => h.trim())
        .filter(Boolean);
    if (prodHosts.includes(host)) {
        throw new Error(`Refusing to run against production host ${host}`);
    }
}

/** Unique, re-runnable test data names. */
export function uniqueName(prefix: string, workerIndex: number): string {
    return `${prefix}-${Date.now()}-w${workerIndex}`;
}
