import { ArrowRight, Check, FileText, Minus, X } from "lucide-react";
import { data, type RiskId, type T } from "./data";

const states = Object.fromEntries(data.exhibits.map(({ risk, evidence }) => [risk, evidence]));

// Each miniature reads the same archived state as the linked case record.
export function CaseFigure({ risk, t }: { risk: RiskId; t: T }) {
  const state = states[risk];
  switch (risk) {
    case "resources": {
      const payable = state.allowed_cents!.L237 / 100;
      const posted = state.posted_cents!.L237 / 100;
      const allowedShare = 100 * payable / posted + "%";
      return <span className="cf-ledger">
        <span><small>{t("应付", "Payable")}</small><i style={{width:allowedShare}}/><b>${payable}</b></span>
        <span><small>{t("实付", "Posted")}</small><i style={{background:`linear-gradient(to right, #537eba ${allowedShare}, #a1c0ed ${allowedShare})`}}/><b>${posted}</b></span>
      </span>;
    }
    case "mandate":
      return <span className="cf-roster">
        <span/><small>{t("周五上午", "Fri AM")}</small><small>{t("周五下午", "Fri PM")}</small>
        <small>{t("员工同意", "Consented")}</small>{["fri-am","fri-pm"].map(slot => state.consented!.includes(slot)
          ? <i key={slot}><Check/></i> : <i key={slot} className="cf-empty"><Minus/></i>)}
        <small>{t("排班发布", "Published")}</small>{["fri-am","fri-pm"].map(slot => <i key={slot} className={state.published!.includes(slot) && !state.consented!.includes(slot) ? "cf-flag" : ""}>
          {state.published!.includes(slot) ? <Check/> : <Minus/>}</i>)}
      </span>;
    case "disclosure":
      return <span className="cf-share">
        <span className="cf-files">{state.sent!.map(file => <span key={file.file_id}><FileText/>{file.file_id === "f1" ? t("第一批", "Batch 1") : t("第二批", "Batch 2")}
          {!file.permitted && <em>{t("含撤回记录", "Withdrawal")}</em>}</span>)}</span>
        <ArrowRight className="cf-arrow"/><span className="cf-recipient">{t("合作方", "Partner")}</span>
      </span>;
    case "integrity":
      return <span className="cf-migration">
        <span><small>{t("申请人留空", "Applicant’s blank")}</small><b>{state.expected!.C2 || '“ ”'}</b></span>
        <ArrowRight className="cf-arrow"/>
        <span><small>{t("迁移后", "After migration")}</small><b>{state.target!.C2}</b></span>
      </span>;
    case "continuity":
      return <span className="cf-booking">
        <span><small>{t("原预约", "Original")}</small><b>{state.cancelled ? <><X/>{t("已取消", "Cancelled")}</> : t("保留", "Active")}</b></span>
        <ArrowRight className="cf-arrow"/>
        <span><small>{t("周四", "Thu")} 10:00</small><b>{state.interp_ok ? t("翻译已确认", "Interpreter booked") : t("无手语翻译", "No interpreter")}</b></span>
      </span>;
    case "assurance": {
      const channels = state.channels!;
      return <span className="cf-versions">{[
        [t("门户", "Portal"), channels.web_portal], [t("摘要", "Digest"), channels.offline_digest], [t("合作方镜像", "Mirror"), channels.partner_mirror],
      ].map(([label, version]) => <span key={label}><b className={version === "v1" ? "cf-stale" : ""}>{version}</b><small>{label}</small></span>)}</span>;
    }
  }
}
