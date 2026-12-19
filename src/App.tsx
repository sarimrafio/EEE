import { useEffect, useState, type AnchorHTMLAttributes } from "react";
import {
  Link,
  Route,
  Routes,
  useLocation,
  useNavigate,
} from "react-router-dom";
import {
  ArrowPathIcon,
  ArrowsRightLeftIcon,
  BoltIcon,
  CpuChipIcon,
  FunnelIcon,
  MoonIcon,
  PuzzlePieceIcon,
  ShareIcon,
  SignalIcon,
  SunIcon,
  ViewColumnsIcon,
} from "@heroicons/react/24/outline";
import type { ComponentType, SVGProps } from "react";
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
import { SiteFooter } from "./components/SiteFooter";

type Mode = "dark" | "light";

/* one icon per lecture, by lecture number: spinning loop, circuit, network of nodes, theorem puzzle, energy passing between coils, resonance waves, filter, three phases */
const lectureIcons: Record<number, ComponentType<SVGProps<SVGSVGElement>>> = {
  1: ArrowPathIcon,
  2: CpuChipIcon,
  3: ShareIcon,
  4: PuzzlePieceIcon,
  5: ArrowsRightLeftIcon,
  6: SignalIcon,
  7: FunnelIcon,
  8: ViewColumnsIcon,
};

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
              const Icon = lectureIcons[l.n] ?? BoltIcon;
              return {
                icon: <Icon className="ic ic-lg" />,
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
        </AppShell>
      </LinkProvider>
    </Theme>
  );
}
