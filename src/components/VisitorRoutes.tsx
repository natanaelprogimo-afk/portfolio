import { ArrowUpRight, BadgeCheck, BriefcaseBusiness } from "lucide-react";
import type { Locale } from "../data/projects";
import { copy } from "../data/copy";

/**
 * One path for the person this site is written for: someone deciding whether to
 * interview a junior developer. The VYRA trust center stays reachable through a
 * small link, but it no longer competes with the hiring brief for attention.
 */
export default function VisitorRoutes({ locale }: { locale: Locale }) {
  const t = copy[locale];
  return (
    <section className="visitor-routes" id="start-here" aria-labelledby="routes-heading">
      <div className="container">
        <div className="routes-heading">
          <span className="section-eyebrow">{t.routeEyebrow}</span>
          <h2 id="routes-heading">{t.routeHeading}</h2>
          <p>{t.routeIntro}</p>
        </div>
        <div className="routes-grid">
          <article className="route-card">
            <div className="route-top">
              <span className="route-icon"><BriefcaseBusiness size={21} aria-hidden="true"/></span>
              <span className="route-eyebrow">{t.routeHiringLabel}</span>
            </div>
            <h3>{t.routeHiringTitle}</h3>
            <p>{t.routeHiringDescription}</p>
            <ul>
              {t.routeHiringBullets.map(item => <li key={item}><BadgeCheck size={16} aria-hidden="true"/>{item}</li>)}
            </ul>
            <a className="route-link" href={import.meta.env.BASE_URL + locale + "/hiring/"}>
              {t.routeHiringAction}<ArrowUpRight size={17} aria-hidden="true"/>
            </a>
          </article>
        </div>
        <p className="route-buyer">
          {t.routeBuyerPrompt}
          <a className="route-buyer-link" href={import.meta.env.BASE_URL + locale + "/trust/"}>
            {t.routeBuyerAction}<ArrowUpRight size={15} aria-hidden="true"/>
          </a>
        </p>
        <p className="routes-disclaimer">{t.routeDisclaimer}</p>
      </div>
    </section>
  );
}
