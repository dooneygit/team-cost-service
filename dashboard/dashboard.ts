import type { TeamCosts } from "./types.js";

const BASE_URL = process.env.BASE_URL ?? "http://127.0.0.1:8000";
const teamId = process.argv[2] ?? "team-1";
const currency = process.argv[3];

function pad(value: string, width: number): string {
  return value.length >= width ? value.slice(0, width) : value.padEnd(width);
}

function padLeft(value: string, width: number): string {
  return value.length >= width ? value.slice(0, width) : value.padStart(width);
}

async function main(): Promise<void> {
  const query = currency ? `?currency=${encodeURIComponent(currency)}` : "";
  const url = `${BASE_URL}/teams/${teamId}/costs${query}`;

  const started = Date.now();
  const response = await fetch(url);
  const elapsedMs = Date.now() - started;

  if (!response.ok) {
    console.error(`GET ${url} -> ${response.status}`);
    console.error(await response.text());
    process.exit(1);
  }

  const team = (await response.json()) as TeamCosts;

  console.log(`\n${team.teamName} (${team.teamId}) — ${team.employeeCount} employees`);
  console.log(
    [pad("EMPLOYEE", 10), pad("NAME", 18), pad("CC", 4), padLeft("SALARY", 14), padLeft("CONTRIB", 12), padLeft("BENEFITS", 10), padLeft("FEE", 9), padLeft("TOTAL", 14)].join(" ")
  );
  console.log("-".repeat(95));

  for (const row of team.employees) {
    console.log(
      [
        pad(String(row.employeeId), 10),
        pad(row.name, 18),
        pad(row.country, 4),
        padLeft(String(row.baseSalary), 14),
        padLeft(String(row.employerContributions), 12),
        padLeft(String(row.benefits), 10),
        padLeft(String(row.platformFee), 9),
        padLeft(String(row.totalCost), 14),
      ].join(" ")
    );
  }

  console.log("-".repeat(95));
  console.log(`TOTAL COST: ${team.totalCost}`);
  console.log(`fetched in ${elapsedMs} ms\n`);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
