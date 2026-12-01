// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface Claim { id: string; text: string; label: string; display_values: string[] }
export interface Question { axis: "resource" | "topology" | "attribute"; key: string[]; H: number; yes: boolean; alive: number }
export interface Score { struct: number; f1: number }
export interface Traced extends Score { asked: number; selected: number; anchor_kept: boolean; trace: Question[] }
export interface RandomRuns extends Score { asked: number; selected: number[]; anchor_kept: number }
export interface Case {
  task: number; prompt: string; pool_size: number; nonempty: number; anchor_in_pool: boolean;
  anchor: Score; entropy_rr: Traced; entropy_global: Traced; random: RandomRuns; pool_mean: Score; pool_best: Score;
}
export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: Claim[];
  primary: { a: string; b: string; n: number; mean: number; ci95: [number, number]; discordant: number; decision: string };
  saved_task: number;
  cases: Case[];
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.cases) || !data.cases.length || !data.primary) throw new Error("unexpected data shape");
  return data;
}
