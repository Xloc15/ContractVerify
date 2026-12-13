import { useEffect, useRef, useState, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { House } from "lucide-react";
import { vi } from "../../i18n/vi";
import "./intake-workspace.css";
import "./workspace-refresh.css";
import "./workspace-motion.css";
import AccountMenu from "./AccountMenu";
import BrandLogo from "./BrandLogo";

export function Stepper({ step }: { step: number }) {
  return <nav aria-label={vi.common.stepsLabel}><ol className="steps">{vi.common.steps.map((label, i) => <li key={label} aria-current={step === i + 1 ? "step" : undefined}><span className="step-number">{i < step - 1 ? "✓" : i + 1}</span>{label}</li>)}</ol></nav>;
}
export default function AppShell({ step, children }: { step: number; children: ReactNode }) {
  const [reminder, setReminder] = useState(false);
  const notified = useRef(false);
  useEffect(() => {
    if (!reminder) return;
    const timer = window.setTimeout(() => setReminder(false), 7000);
    return () => window.clearTimeout(timer);
  }, [reminder]);
  function remind(target: EventTarget) {
    if (step > 2 || notified.current || !(target instanceof HTMLElement) || !target.closest("input, select, textarea")) return;
    notified.current = true;
    setReminder(true);
  }
  return <div className="intake"><a className="skip-link" href="#workspace-main">{vi.common.skip}</a><header className="app-header"><Link to="/" className="brand" aria-label="ContractVerify — Trang chủ"><BrandLogo /></Link><div className="app-header-actions"><Link to="/" className="home-link"><House size={16} aria-hidden="true" />Về trang chủ</Link><AccountMenu /></div></header>{step > 0 && <Stepper step={step} />}{reminder && <aside className="reading-toast" aria-label="Nhắc kiểm tra thông tin"><p role="status"><strong>Đọc rõ trước khi ký</strong><span>Đối chiếu thông tin với hợp đồng trước khi xác nhận.</span></p><button type="button" aria-label="Đóng lời nhắc" onClick={() => setReminder(false)}>×</button></aside>}<main id="workspace-main" tabIndex={-1} onFocusCapture={e => remind(e.target)} onChangeCapture={e => remind(e.target)}>{children}</main><footer>{vi.common.disclaimer}</footer></div>;
}
