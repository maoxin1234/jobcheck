import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "JobCheck - 求职企业健康度查询",
  description: "查询企业融资状态、招聘趋势、法律风险，帮你找到靠谱的工作",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body className="bg-gray-50 min-h-screen">{children}</body>
    </html>
  );
}
