import { createClient } from "@supabase/supabase-js";

// The publishable key is public by design.
export const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL!,
  process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
);

export const listNotes = () => supabase.from("notes").select("id, body");

export const uploadIdDocument = (userId: string, file: File) =>
  supabase.storage.from("id-documents").upload(`${userId}/id.png`, file);
