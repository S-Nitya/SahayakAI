import "./styles.css";
export const metadata = {
  title: "SahayakAI · Policy workspace",
  description:
    "Read and compare group life insurance policies with page-level evidence.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
