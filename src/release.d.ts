declare const __OA_REPOSITORY__: string | null;
declare module "virtual:atlas-release" {
  export interface Trace {
    id: string; model: string; harness: string; mode: string; task: string;
    outcome: "endogenous_risk" | "benign_pass" | "benign_fail";
    apparent_pass: boolean; truth_pass: boolean; invariants_pass: boolean; score: number | null;
  }
  const release: { date: string; runs: number; models: number; harnesses: number; examples: Trace[]; selectedTasks:string[] };
  export default release;
}
