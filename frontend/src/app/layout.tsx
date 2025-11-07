import './globals.css';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'InsightEdge Finance',
  description: 'Real-Time Financial Risk & News Intelligence Dashboard',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        {children}
      </body>
    </html>
  );
}