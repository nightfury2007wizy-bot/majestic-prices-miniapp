export function localizedName<T extends { name: string; name_ru?: string | null }>(
  row: T,
  lang: string,
): string {
  if (lang.startsWith("ru") && row.name_ru) return row.name_ru;
  return row.name;
}
