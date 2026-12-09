import { PLAN_TIERS, RATE_LIMIT_PER_MIN, PlanTier } from "./limits";

export function isAllowed(requestsInWindow: number, tier: PlanTier): boolean {
  if (!PLAN_TIERS.includes(tier)) {
    return false;
  }
  const multiplier = tier === "enterprise" ? 5 : tier === "pro" ? 2 : 1;
  return requestsInWindow <= RATE_LIMIT_PER_MIN * multiplier;
}
