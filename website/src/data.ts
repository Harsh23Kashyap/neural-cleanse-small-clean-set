// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface Claim { id: string; text: string; display_values: string[]; label: string }

export interface Arm { l1_png: number; steps_run: number; max_steps: number; capped: boolean; flagged: boolean; mask_hex: string; mask_sha256: string }

export interface Case {
  label: number;
  infected: boolean;
  ratio: number;
  ratio_text: string;
  arms: { full: Arm; pool100: Arm };
  claim_ids: string[];
  norm_text?: { full: string; pool100: string };
  box_share_text?: { full: string; pool100: string };
}

export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: Claim[];
  verdict: string;
  trigger_box: [number, number];
  cases: Case[];
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.cases) || data.cases.length === 0) throw new Error("unexpected data shape");
  if (!data.cases.every((c) => c.arms?.full?.mask_hex && c.arms?.pool100?.mask_hex)) throw new Error("a case lacks a mask");
  return data;
}
