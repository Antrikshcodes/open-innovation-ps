import "@fontsource-variable/inter/index.css";
import "./globals.css";
import Shell from "@/components/shell";
export const metadata = {
  title: "SiteGuard AI · Safety console",
  description: "See the risk. Prevent the incident.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
