import "./globals.css";
export const metadata = { title: "Nextstep.edu" };
export default function L({ children }) {
  return <html lang="en"><body className="bg-slate-50 text-slate-900 dark:bg-slate-900 dark:text-slate-100">{children}</body></html>;
}
