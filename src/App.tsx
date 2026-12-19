import { useEffect, useState, type AnchorHTMLAttributes } from "react";
import {
  Link,
  Route,
  Routes,
  useLocation,
  useNavigate,
} from "react-router-dom";
import { BoltIcon, MoonIcon, SunIcon } from "@heroicons/react/24/outline";
import { LectureIcon } from "./components/LectureIcons";
import { AppShell } from "@astryxdesign/core/AppShell";
import { Button } from "@astryxdesign/core/Button";
import { LinkProvider } from "@astryxdesign/core/Link";
import { NavIcon } from "@astryxdesign/core/NavIcon";
import { Theme } from "@astryxdesign/core/theme";
import {
  TopNav,
  TopNavHeading,
  TopNavItem,
  TopNavMenu,
} from "@astryxdesign/core/TopNav";
import { hasFormulas, hasQbank, lectures, site } from "./lib/content";
import { acsTheme } from "./themes/acs/acsTheme";
import { Home } from "./pages/Home";
import { LecturePage } from "./pages/Lecture";
import { FormulasPage } from "./pages/Formulas";
import { QBankPage } from "./pages/QBank";
import { SiteFooter, SiteCredit } from "./components/SiteFooter";

type Mode = "dark" | "light";


function readMode(): Mode {
  try {
    return localStorage.getItem("acs-theme") === "light" ? "light" : "dark";
  } catch {
    return "dark";
  }
}

/** Lets every Astryx href navigate inside the app without a page load. */
function RouterLink({
  href,
  children,
  ...rest
}: AnchorHTMLAttributes<HTMLAnchorElement>) {
  if (!href || /^(https?:|mailto:|#)/.test(href)) {
    return (
      <a href={href} {...rest}>
        {children}
      </a>
    );
  }
  return (
    <Link to={href} {...rest}>
      {children}
    </Link>
  );
}

function Navigation({
  mode,
  onToggleMode,
}: {
  mode: Mode;
  onToggleMode: () => void;
}) {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  return (
    <TopNav
      label="Main navigation"
      heading={
        <TopNavHeading
          heading={site.title}
          headingHref="/"
          logo={<NavIcon icon={<BoltIcon className="ic" />} />}
        />
      }
      startContent={
        <>
          <TopNavItem label="Home" href="/" isSelected={pathname === "/"} />
          <TopNavMenu
            label="Lectures"
            items={lectures.map((l) => {
              return {
                icon: <LectureIcon n={l.n} className="ic-lecture" />,
                title: `${l.n}. ${l.short}`,
                description: l.built ? l.time : "Coming soon",
                ...(l.built
                  ? { href: `/lecture/${l.n}` }
                  : { onClick: () => undefined }),
              };
            })}
          />
          {hasQbank && (
            <TopNavItem
              label="Question bank"
              href="/question-bank"
              isSelected={pathname === "/question-bank"}
            />
          )}
          {hasFormulas ? (
            <TopNavItem
              label="Formula sheet"
              href="/formulas"
              isSelected={pathname === "/formulas"}
            />
          ) : (
            <TopNavItem label="Formula sheet (soon)" isDisabled />
          )}
        </>
      }
      endContent={
        <Button
          variant="ghost"
          isIconOnly
          label={
            mode === "dark" ? "Switch to light theme" : "Switch to dark theme"
          }
          icon={
            mode === "dark" ? (
              <SunIcon className="ic" />
            ) : (
              <MoonIcon className="ic" />
            )
          }
          onClick={onToggleMode}
        />
      }
    />
  );
}

export function App() {
  const [mode, setMode] = useState<Mode>(readMode);
  const { pathname, hash } = useLocation();

  useEffect(() => {
    document.documentElement.style.colorScheme = mode;
    try {
      localStorage.setItem("acs-theme", mode);
    } catch {
      /* ignore */
    }
  }, [mode]);

  useEffect(() => {
    if (!hash) window.scrollTo(0, 0);
  }, [pathname, hash]);

  return (
    <Theme theme={acsTheme} mode={mode}>
      <LinkProvider component={RouterLink}>
        <AppShell
          height="auto"
          topNav={
            <Navigation
              mode={mode}
              onToggleMode={() => setMode(mode === "dark" ? "light" : "dark")}
            />
          }
        >
          <Routes>
            <Route path="/" element={<Home mode={mode} />} />
            <Route path="/lecture/:n" element={<LecturePage />} />
            <Route path="/formulas" element={<FormulasPage />} />
            <Route path="/question-bank" element={<QBankPage />} />
            <Route path="*" element={<Home mode={mode} />} />
          </Routes>
          <SiteFooter />
          <SiteCredit />
        </AppShell>
      </LinkProvider>
    </Theme>
  );
}
