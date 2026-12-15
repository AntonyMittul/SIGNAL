import { useEffect, useMemo, useState, type CSSProperties, type FormEvent } from "react";

type IconName = "appearance" | "arrow" | "bookmark" | "check" | "chevron" | "clock" | "close" | "menu" | "search";

function Icon({ name, size = 18 }: { name: IconName; size?: number }) {
  const paths: Record<IconName, React.ReactNode> = {
    appearance: (
      <>
        <circle cx="12" cy="12" r="4" />
        <path d="M12 2v2M12 20v2M4.93 4.93l1.42 1.42M17.65 17.65l1.42 1.42M2 12h2M20 12h2M4.93 19.07l1.42-1.42M17.65 6.35l1.42-1.42" />
      </>
    ),
    arrow: (
      <>
        <path d="M5 12h14" />
        <path d="m13 6 6 6-6 6" />
      </>
    ),
    bookmark: <path d="M6 4.8A1.8 1.8 0 0 1 7.8 3h8.4A1.8 1.8 0 0 1 18 4.8V21l-6-4-6 4V4.8Z" />,
    check: <path d="m5 12 4 4L19 6" />,
    chevron: <path d="m9 18 6-6-6-6" />,
    clock: (
      <>
        <circle cx="12" cy="12" r="9" />
        <path d="M12 7v5l3 2" />
      </>
    ),
    close: (
      <>
        <path d="m6 6 12 12" />
        <path d="m18 6-12 12" />
      </>
    ),
    menu: (
      <>
        <path d="M4 7h16" />
        <path d="M4 12h16" />
        <path d="M4 17h16" />
      </>
    ),
    search: (
      <>
        <circle cx="11" cy="11" r="7" />
        <path d="m20 20-4-4" />
      </>
    ),
  };

  return (
    <svg
      aria-hidden="true"
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {paths[name]}
    </svg>
  );
}

type NewsArticle = {
  id: number;
  title: string;
  url: string;
  image_url: string | null;
  source_name: string | null;
  source_domain: string | null;
  discovered_at: string | null;
  category: { name: string; slug: string } | null;
  short_summary: string | null;
};

type NewsArticleDetail = NewsArticle & {
  published_at: string | null;
  language: string | null;
  source_country: string | null;
  detailed_summary: string | null;
  key_points: string[] | null;
  why_it_matters: string | null;
  entities: string[] | null;
  summary_status: string;
};

type Story = {
  id: number;
  category: string;
  title: string;
  excerpt: string;
  source: string;
  time: string;
  art: string;
  url: string;
  imageUrl: string | null;
};

type AuthUser = { email: string; name: string; provider: "email" | "google"; token: string };

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || (import.meta.env.PROD ? "https://signal-cbvo.onrender.com/api" : "http://127.0.0.1:8000/api");

const topics = [
  "All stories",
  "Artificial Intelligence",
  "Computer Science",
  "Software and Development",
  "Cybersecurity",
  "Technology",
  "Companies and Business",
];

const topicSlugs: Record<string, string> = {
  "Artificial Intelligence": "artificial-intelligence",
  "Computer Science": "computer-science",
  "Software and Development": "software-development",
  Cybersecurity: "cybersecurity",
  Technology: "technology",
  "Companies and Business": "companies-business",
};

const artForCategory: Record<string, string> = {
  "Artificial Intelligence": "models",
  "Computer Science": "quantum",
  "Software and Development": "models",
  Cybersecurity: "security",
  Technology: "work",
  "Companies and Business": "climate",
};

function formatDiscoveryTime(value: string | null) {
  if (!value) return "Recently discovered";
  return new Intl.DateTimeFormat("en", { dateStyle: "medium", timeStyle: "short" }).format(
    new Date(value),
  );
}

function generatedVisualStyle(title: string): CSSProperties {
  let hash = 0;
  for (const character of title) hash = (hash * 31 + character.charCodeAt(0)) | 0;
  const hue = Math.abs(hash) % 360;
  const accent = (hue + 48) % 360;
  return {
    "--story-hue": `${hue} 58% 30%`,
    "--story-accent": `${accent} 82% 72%`,
  } as CSSProperties;
}

function RichText({ text, terms = [] }: { text: string; terms?: string[] }) {
  const emphasis = terms.filter((term) => term.trim().length > 2).sort((a, b) => b.length - a.length);
  const pattern = emphasis.length ? new RegExp(`(${emphasis.map((term) => term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})`, "gi") : null;
  return (
    <>
      {text.split(/\n\s*\n/).map((paragraph, index) => (
        <p key={`${paragraph}-${index}`}>
          {paragraph.split(pattern || /(?!)/g).map((part, partIndex) => {
            const isTerm = emphasis.some((term) => term.toLocaleLowerCase() === part.toLocaleLowerCase());
            return isTerm ? <strong key={`${part}-${partIndex}`}>{part}</strong> : part;
          })}
        </p>
      ))}
    </>
  );
}

function toStory(article: NewsArticle): Story {
  const category = article.category?.name || "Technology";
  return {
    id: article.id,
    category,
    title: article.title,
    excerpt: article.short_summary || "Detailed AI summary is not available yet.",
    source: article.source_name || article.source_domain || "Unknown source",
    time: formatDiscoveryTime(article.discovered_at),
    art: artForCategory[category] || "security",
    url: article.url,
    imageUrl: article.image_url,
  };
}

function ArticleDetailView({
  article,
  isLoading,
  error,
  onBack,
}: {
  article: NewsArticleDetail | null;
  isLoading: boolean;
  error: string;
  onBack: () => void;
}) {
  if (isLoading) {
    return <section className="article-detail loading-detail">Loading article intelligence…</section>;
  }
  if (error || !article) {
    return (
      <section className="article-detail loading-detail">
        <p>{error || "Article not found."}</p>
        <button className="detail-back" onClick={onBack}>Back to stories</button>
      </section>
    );
  }
  const category = article.category?.name || "Technology";
  const emphasisTerms = [category, ...(article.entities || [])];
  return (
    <section className="article-detail">
      <button className="detail-back" onClick={onBack}>← Back to stories</button>
      <p className="eyebrow dark"><span /> {category}</p>
      <h1>{article.title}</h1>
      <div className="detail-meta">
        <span>{article.source_name || article.source_domain || "Unknown source"}</span>
        <span><Icon name="clock" size={14} /> Discovered {formatDiscoveryTime(article.discovered_at)}</span>
      </div>
      {article.detailed_summary ? (
        <div className="detail-copy">
          <h2>Summary</h2>
          <RichText text={article.detailed_summary} terms={emphasisTerms} />
          {article.key_points?.length ? <>
            <h2>Key takeaways</h2>
            <ul>{article.key_points.map((point) => <li key={point}><RichText text={point} terms={emphasisTerms} /></li>)}</ul>
          </> : null}
          {article.why_it_matters ? <>
            <h2>Why it matters</h2>
            <RichText text={article.why_it_matters} terms={emphasisTerms} />
          </> : null}
        </div>
      ) : (
        <div className="detail-unavailable">
          <h2>Summary coming soon</h2>
          <p>This article has been collected, but an AI summary is not available yet.</p>
        </div>
      )}
      <a className="primary-button detail-source-link" href={article.url} target="_blank" rel="noopener noreferrer">
        Read Article <Icon name="arrow" />
      </a>
    </section>
  );
}

function SavedStoriesView({
  stories,
  onOpen,
  onToggleBookmark,
  onBack,
}: {
  stories: Story[];
  onOpen: (id: number) => void;
  onToggleBookmark: (id: number) => void;
  onBack: () => void;
}) {
  return (
    <section className="latest-section saved-section" id="saved">
      <button className="detail-back" onClick={onBack}>← Back to latest</button>
      <div className="section-heading">
        <div>
          <p className="eyebrow dark"><span /> Your reading list</p>
          <h2>Saved <em>stories</em></h2>
        </div>
        <p>Articles you saved for later, kept in this browser.</p>
      </div>
      {stories.length ? (
        <div className="story-grid">
          {stories.map((story) => (
            <article className="story-card" key={story.id} onClick={() => onOpen(story.id)} role="button" tabIndex={0}>
              <div className={`story-art ${story.imageUrl ? "has-image" : "generated"} ${story.art}`} style={story.imageUrl ? undefined : generatedVisualStyle(story.title)}>
                {story.imageUrl ? <img src={story.imageUrl} alt="" loading="lazy" /> : null}
                <span className="art-orbit orbit-one" /><span className="art-orbit orbit-two" /><span className="art-core" /><div className="art-grid" />
              </div>
              <div className="story-body">
                <div className="story-meta"><span>{story.category}</span><button className="saved" onClick={(event) => { event.stopPropagation(); onToggleBookmark(story.id); }} aria-label="Remove bookmark"><Icon name="check" /></button></div>
                <h3>{story.title}</h3>
                <p>{story.excerpt}</p>
                <div className="story-footer"><span>{story.source}</span><span><Icon name="clock" size={14} /> {story.time}</span></div>
              </div>
            </article>
          ))}
        </div>
      ) : (
        <div className="empty-state saved-empty"><p>You haven’t saved any stories yet.</p><button onClick={onBack}>Explore latest stories</button></div>
      )}
    </section>
  );
}

function AboutModal({ onClose }: { onClose: () => void }) {
  return (
    <div className="modal-backdrop" role="presentation" onClick={onClose}>
      <section className="about-modal" role="dialog" aria-modal="true" aria-labelledby="about-title" onClick={(event) => event.stopPropagation()}>
        <button className="modal-close" onClick={onClose} aria-label="Close About dialog">
          <Icon name="close" size={20} />
        </button>
        <p className="eyebrow dark"><span /> About Signal</p>
        <h2 id="about-title">Technology intelligence, <em>made clear.</em></h2>
        <p>
          SIGNAL is built for curious computer science graduates, developers, and technology-minded readers who want to understand what is changing in AI, software, cybersecurity, and the technology business.
        </p>
        <p>
          It gathers relevant reporting, filters out the noise, and turns important developments into concise, readable summaries—so you can learn faster and keep up with the world without searching through dozens of sources.
        </p>
      </section>
    </div>
  );
}

function AuthModal({ mode, onClose, onSuccess }: { mode: "sign-in" | "sign-up"; onClose: () => void; onSuccess: (user: AuthUser) => void }) {
  const [authMode, setAuthMode] = useState(mode);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const googleSignIn = () => {
    const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID as string | undefined;
    const googleApi = (window as Window & { google?: any }).google;
    if (!clientId || !googleApi?.accounts?.id) {
      setError("Google sign-in needs a Google client ID in the environment configuration.");
      return;
    }
    googleApi.accounts.id.initialize({
      client_id: clientId,
      callback: (response: { credential: string }) => {
        try {
          const payload = JSON.parse(atob(response.credential.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));
          fetch(`${API_BASE_URL}/auth/google`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ credential: response.credential }) })
            .then(async (result) => { const data = await result.json(); if (!result.ok) throw new Error(data.detail || "Google sign-in failed"); return data; })
            .then((data) => onSuccess({ ...data.user, provider: "google", token: data.token }))
            .catch((cause) => setError(cause instanceof Error ? cause.message : "Google sign-in failed."));
        } catch {
          setError("Google sign-in could not be completed. Please try again.");
        }
      },
    });
    googleApi.accounts.id.prompt();
  };

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    if (!email.trim() || !password.trim()) {
      setError("Enter your email address and password to continue.");
      return;
    }
    const normalizedEmail = email.trim().toLowerCase();
    try {
      const response = await fetch(`${API_BASE_URL}/auth/${authMode === "sign-in" ? "login" : "register"}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email: normalizedEmail, password }) });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.detail || "Authentication failed");
      onSuccess({ ...payload.user, provider: "email", token: payload.token });
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Authentication failed. Please try again.");
    }
  };

  return (
    <div className="modal-backdrop" role="presentation" onClick={onClose}>
      <section className="auth-modal" role="dialog" aria-modal="true" aria-labelledby="auth-title" onClick={(event) => event.stopPropagation()}>
        <button className="modal-close" onClick={onClose} aria-label="Close sign in dialog"><Icon name="close" size={20} /></button>
        <p className="eyebrow dark"><span /> SIGNAL account</p>
        <h2 id="auth-title">Keep the signal <em>close.</em></h2>
        <p className="auth-intro">Sign in to save stories and return to them whenever you need.</p>
        <form onSubmit={submit} className="auth-form">
          <label htmlFor="auth-email">Email address</label>
          <input id="auth-email" type="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="you@example.com" autoComplete="email" required />
          <label htmlFor="auth-password">Password</label>
          <input id="auth-password" type="password" value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Your password" autoComplete={authMode === "sign-in" ? "current-password" : "new-password"} required />
          {error && <p className="auth-error">{error}</p>}
          <button className="auth-submit" type="submit">{authMode === "sign-in" ? "Sign in" : "Create account"}<Icon name="arrow" size={16} /></button>
        </form>
        <div className="auth-divider"><span>or</span></div>
        <button className="google-button" type="button" onClick={googleSignIn}><span className="google-g">G</span> Continue with Google</button>
        <p className="auth-switch">{authMode === "sign-in" ? "New to SIGNAL?" : "Already have an account?"} <button type="button" onClick={() => { setAuthMode(authMode === "sign-in" ? "sign-up" : "sign-in"); setError(""); }}>{authMode === "sign-in" ? "Create an account" : "Sign in"}</button></p>
      </section>
    </div>
  );
}

const trending = [
  {
    number: "01",
    title: "Open-source AI models are closing the gap",
    source: "AI & Machine Learning",
    time: "18 min read",
  },
  {
    number: "02",
    title: "Why spatial computing is having its real moment now",
    source: "Emerging Technology",
    time: "7 min read",
  },
  {
    number: "03",
    title: "Inside the race to build sovereign cloud infrastructure",
    source: "Global Technology",
    time: "11 min read",
  },
];

const demoStories = [
  {
    id: 1,
    category: "Cybersecurity",
    title: "The new playbook for defending the AI-powered enterprise",
    excerpt:
      "Security leaders are rebuilding their stacks as autonomous threats begin to move at machine speed.",
    source: "Protocol",
    time: "4 hours ago",
    art: "security",
  },
  {
    id: 2,
    category: "Science",
    title: "Quantum networks just crossed a critical distance barrier",
    excerpt:
      "A breakthrough in stable entanglement could accelerate the arrival of a truly secure quantum internet.",
    source: "New Scientist",
    time: "6 hours ago",
    art: "quantum",
  },
  {
    id: 3,
    category: "Future of Work",
    title: "What the first generation of AI-native companies looks like",
    excerpt:
      "Small teams, ambitious scope, and software agents everywhere: a new operating model is taking shape.",
    source: "The Information",
    time: "Yesterday",
    art: "work",
  },
  {
    id: 4,
    category: "Startups",
    title: "The climate tech founders solving for resilience, not hype",
    excerpt:
      "A global class of builders is turning extreme-weather adaptation into a fast-growing industry.",
    source: "Sifted",
    time: "Yesterday",
    art: "climate",
  },
  {
    id: 5,
    category: "Artificial Intelligence",
    title: "Small language models are moving intelligence to the edge",
    excerpt:
      "Efficient models are bringing private, personalized AI to devices without a trip to the cloud.",
    source: "MIT Technology Review",
    time: "2 days ago",
    art: "models",
  },
  {
    id: 6,
    category: "Science",
    title: "The next generation of batteries is finally leaving the lab",
    excerpt:
      "Solid-state breakthroughs promise safer vehicles and a radically more flexible energy grid.",
    source: "Wired",
    time: "2 days ago",
    art: "battery",
  },
];

export default function App() {
  const [activeTopic, setActiveTopic] = useState("All stories");
  const [searchOpen, setSearchOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [savedStories, setSavedStories] = useState<Story[]>([]);
  const [bookmarks, setBookmarks] = useState<number[]>([]);
  const [savedView, setSavedView] = useState(false);
  const [aboutOpen, setAboutOpen] = useState(false);
  const [authOpen, setAuthOpen] = useState(false);
  const [authMode, setAuthMode] = useState<"sign-in" | "sign-up">("sign-in");
  const [user, setUser] = useState<AuthUser | null>(() => {
    try {
      const saved = JSON.parse(window.localStorage.getItem("signal:user") || "null");
      return saved?.token ? saved : null;
    } catch { return null; }
  });
  const [appearance, setAppearance] = useState<"default" | "light" | "dark">(() => {
    const saved = window.localStorage.getItem("signal:appearance");
    return saved === "light" || saved === "dark" ? saved : "default";
  });
  const [appearanceOpen, setAppearanceOpen] = useState(false);
  const [showAll, setShowAll] = useState(false);
  const [stories, setStories] = useState<Story[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [apiError, setApiError] = useState("");
  const [selectedArticleId, setSelectedArticleId] = useState<number | null>(null);
  const [selectedArticle, setSelectedArticle] = useState<NewsArticleDetail | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState("");

  useEffect(() => {
    // Remove credentials written by the pre-server authentication prototype.
    window.localStorage.removeItem("signal:accounts");
  }, []);

  useEffect(() => {
    if (!user) return;
    try {
      fetch(`${API_BASE_URL}/auth/saved`, { headers: { Authorization: `Bearer ${user.token}` } })
        .then(async (response) => { if (!response.ok) throw new Error("Saved stories could not be loaded"); return response.json(); })
        .then((items: NewsArticle[]) => { const cards = items.map(toStory); setSavedStories(cards); setBookmarks(cards.map((story) => story.id)); })
        .catch(() => { setSavedStories([]); setBookmarks([]); });
    } catch { setSavedStories([]); setBookmarks([]); }
  }, [user]);

  useEffect(() => {
    window.localStorage.setItem("signal:appearance", appearance);
  }, [appearance]);

  useEffect(() => {
    const missingStories = stories.filter((story) => bookmarks.includes(story.id) && !savedStories.some((saved) => saved.id === story.id));
    if (missingStories.length) setSavedStories((current) => [...current, ...missingStories]);
  }, [bookmarks, savedStories, stories]);

  useEffect(() => {
    const controller = new AbortController();
    const params = new URLSearchParams({ limit: "50" });
    if (!savedView && activeTopic !== "All stories") params.set("category", topicSlugs[activeTopic] || activeTopic);
    if (!savedView && query.trim()) params.set("search", query.trim());

    setIsLoading(true);
    setApiError("");
    fetch(`${API_BASE_URL}/news?${params.toString()}`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error(`News API returned ${response.status}`);
        return response.json();
      })
      .then((payload: { items: NewsArticle[] }) => setStories(payload.items.map(toStory)))
      .catch((error: unknown) => {
        if (error instanceof DOMException && error.name === "AbortError") return;
        setApiError("We couldn’t load the live news feed. Check that the backend is running.");
      })
      .finally(() => setIsLoading(false));

    return () => controller.abort();
  }, [activeTopic, query, savedView]);

  useEffect(() => {
    if (selectedArticleId === null) return;
    const controller = new AbortController();
    setDetailLoading(true);
    setDetailError("");
    setSelectedArticle(null);
    fetch(`${API_BASE_URL}/news/${selectedArticleId}`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error("Article could not be loaded");
        return response.json();
      })
      .then((payload: NewsArticleDetail) => setSelectedArticle(payload))
      .catch((error: unknown) => {
        if (error instanceof DOMException && error.name === "AbortError") return;
        setDetailError("We couldn’t load this article.");
      })
      .finally(() => setDetailLoading(false));
    window.scrollTo({ top: 0, behavior: "smooth" });
    return () => controller.abort();
  }, [selectedArticleId]);

  const filteredStories = useMemo(() => {
    const visible = savedView ? savedStories : stories;
    return showAll || savedView ? visible : visible.slice(0, 3);
  }, [savedStories, savedView, showAll, stories]);

  const liveTrending = stories.slice(0, 3).map((story, index) => ({
    number: `0${index + 1}`,
    title: story.title,
    source: story.category,
    time: story.time,
  }));

  const toggleBookmark = (id: number) => {
    if (!user) {
      setAuthMode("sign-in");
      setAuthOpen(true);
      return;
    }
    const isSaved = bookmarks.includes(id);
    fetch(`${API_BASE_URL}/auth/saved/${id}`, { method: isSaved ? "DELETE" : "POST", headers: { Authorization: `Bearer ${user.token}` } })
      .then((response) => { if (!response.ok) throw new Error("Saved story update failed"); setBookmarks((current) => isSaved ? current.filter((item) => item !== id) : [...current, id]); if (isSaved) setSavedStories((current) => current.filter((story) => story.id !== id)); else { const story = stories.find((item) => item.id === id); if (story) setSavedStories((current) => current.some((item) => item.id === id) ? current : [...current, story]); } })
      .catch(() => setApiError("We couldn’t update your saved stories. Please try again."));
  };

  const openArticle = (id: number) => setSelectedArticleId(id);
  const openSaved = () => {
    if (!user) {
      setAuthMode("sign-in");
      setAuthOpen(true);
      return;
    }
    setSelectedArticleId(null);
    setSavedView(true);
    setActiveTopic("All stories");
    setQuery("");
  };
  const openLatest = () => setSavedView(false);
  const openAbout = (event: React.MouseEvent<HTMLAnchorElement>) => {
    event.preventDefault();
    setAboutOpen(true);
    setMenuOpen(false);
  };
  const completeAuth = (nextUser: AuthUser) => {
    setUser(nextUser);
    window.localStorage.setItem("signal:user", JSON.stringify(nextUser));
    setAuthOpen(false);
  };
  const signOut = () => {
    setUser(null);
    window.localStorage.removeItem("signal:user");
    setSavedStories([]);
    setBookmarks([]);
    setSavedView(false);
  };

  return (
    <div className={`site-shell theme-${appearance}`}>
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />

      <header className="topbar">
        <a className="brand" href="#" aria-label="Signal home">
          <span className="brand-mark">
            <i />
            <i />
            <i />
          </span>
          SIGNAL<span className="brand-dot">.</span>
        </a>

        <nav className="desktop-nav" aria-label="Main navigation">
          <a className={!savedView ? "active" : ""} href="#latest" onClick={openLatest}>
            Latest
          </a>
          <a href="#topics">Topics</a>
          <a href="#about" onClick={openAbout}>About</a>
          <a className={savedView ? "active" : ""} href="#saved" onClick={(event) => { event.preventDefault(); openSaved(); }}>Saved</a>
          {user ? <button className="sign-in-link" onClick={signOut}>Sign out</button> : <button className="sign-in-link" onClick={() => { setAuthMode("sign-in"); setAuthOpen(true); }}>Sign in</button>}
        </nav>

        <div className="header-actions">
          <div className="appearance-control">
            <button className="appearance-button" onClick={() => setAppearanceOpen(!appearanceOpen)} aria-label="Change appearance" aria-expanded={appearanceOpen}>
              <Icon name="appearance" size={18} />
            </button>
            {appearanceOpen && (
              <div className="appearance-menu" role="menu" aria-label="Appearance options">
                {(["light", "dark", "default"] as const).map((mode) => (
                  <button key={mode} className={appearance === mode ? "active" : ""} onClick={() => { setAppearance(mode); setAppearanceOpen(false); }} role="menuitemradio" aria-checked={appearance === mode}>
                    <span className={`appearance-swatch ${mode}`} /> {mode[0].toUpperCase() + mode.slice(1)}
                  </button>
                ))}
              </div>
            )}
          </div>
          <button
            className="menu-button"
            onClick={() => setMenuOpen(!menuOpen)}
            aria-label="Open navigation"
          >
            <Icon name={menuOpen ? "close" : "menu"} size={22} />
          </button>
        </div>

        {menuOpen && (
          <nav className="mobile-nav" aria-label="Mobile navigation">
            <a href="#latest" onClick={() => { setMenuOpen(false); openLatest(); }}>
              Latest
            </a>
            <a href="#topics" onClick={() => setMenuOpen(false)}>
              Topics
            </a>
            <a href="#about" onClick={openAbout}>
              About
            </a>
            <a href="#saved" onClick={() => { setMenuOpen(false); openSaved(); }}>Saved</a>
            <button onClick={() => { setMenuOpen(false); user ? signOut() : (setAuthMode("sign-in"), setAuthOpen(true)); }}>{user ? "Sign out" : "Sign in"}</button>
          </nav>
        )}
      </header>

      <main>
        {selectedArticleId !== null ? (
          <ArticleDetailView
            article={selectedArticle}
            isLoading={detailLoading}
            error={detailError}
            onBack={() => setSelectedArticleId(null)}
          />
        ) : savedView ? (
          <SavedStoriesView stories={filteredStories} onOpen={openArticle} onToggleBookmark={toggleBookmark} onBack={openLatest} />
        ) : <>
        <section className="hero">
          <img
            src="/assets/ai-world-hero.png"
            alt="Robotic hand interacting with a digital globe"
          />
          <div className="hero-shade" />
          <div className="hero-grid" />
          <div className="hero-content">
            <p className="eyebrow">
              <span /> Intelligence for what’s next
            </p>
            <h1>
              The world is changing.
              <br />
              <em>Stay ahead of it.</em>
            </h1>
            <p className="hero-copy">
              Essential reporting on artificial intelligence, emerging technology, and the forces
              reshaping our future.
            </p>
            <a href="#latest" className="primary-button">
              Explore today’s stories <Icon name="arrow" />
            </a>
          </div>
          <div className="hero-status">
            <span className="pulse" />
            <div>
              <strong>Live intelligence</strong>
              <small>Updated 12 min ago</small>
            </div>
          </div>
        </section>

        <section className="trending-section" aria-labelledby="trending-title">
          <div className="section-label">
            <span>Now trending</span>
            <p>What the world is reading</p>
          </div>
          <div className="trend-list">
            {liveTrending.map((item) => (
              <a href="#latest" className="trend-item" key={item.number}>
                <span className="trend-number">{item.number}</span>
                <div>
                  <h3>{item.title}</h3>
                  <p>
                    {item.source} <i /> {item.time}
                  </p>
                </div>
                <span className="trend-arrow">
                  <Icon name="chevron" />
                </span>
              </a>
            ))}
          </div>
        </section>

        <section className="latest-section" id="latest">
          <div className="section-heading">
            <div>
              <p className="eyebrow dark">
                <span /> Curated intelligence
              </p>
              <h2>
                Latest <em>stories</em>
              </h2>
            </div>
            <p>
              The signal in the noise — selected and contextualized by our global editorial team.
            </p>
          </div>

          <div className="topic-row" id="topics" aria-label="Filter by topic">
            {topics.map((topic) => (
              <button
                className={activeTopic === topic ? "active" : ""}
                onClick={() => {
                  setActiveTopic(topic);
                  setShowAll(false);
                }}
                key={topic}
              >
                {topic}
              </button>
            ))}
            <button className="topic-search-button" onClick={() => setSearchOpen(!searchOpen)} aria-label={searchOpen ? "Close search" : "Search stories"}>
              <Icon name={searchOpen ? "close" : "search"} size={16} />
            </button>
            {searchOpen && (
              <div className="search-panel">
                <Icon name="search" />
                <input
                  autoFocus
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  placeholder="Search AI, software, companies..."
                  aria-label="Search stories"
                />
                <span>ESC</span>
              </div>
            )}
          </div>

          <div className="story-grid">
            {isLoading ? (
              <div className="empty-state">
                <p>Loading live intelligence…</p>
              </div>
            ) : apiError ? (
              <div className="empty-state">
                <p>{apiError}</p>
              </div>
            ) : filteredStories.map((story, index) => (
              <article
                className={`story-card ${index === 0 ? "featured" : ""}`}
                key={story.id}
                onClick={() => openArticle(story.id)}
                onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") openArticle(story.id); }}
                role="button"
                tabIndex={0}
              >
                <div
                  className={`story-art ${story.imageUrl ? "has-image" : "generated"} ${story.art}`}
                  style={story.imageUrl ? undefined : generatedVisualStyle(story.title)}
                >
                  {story.imageUrl ? <img src={story.imageUrl} alt="" loading="lazy" /> : null}
                  <span className="art-orbit orbit-one" />
                  <span className="art-orbit orbit-two" />
                  <span className="art-core" />
                  <div className="art-grid" />
                </div>
                <div className="story-body">
                  <div className="story-meta">
                    <span>{story.category}</span>
                    <button
                      className={bookmarks.includes(story.id) ? "saved" : ""}
                      onClick={(event) => { event.stopPropagation(); toggleBookmark(story.id); }}
                      aria-label={
                        bookmarks.includes(story.id) ? "Remove bookmark" : "Bookmark story"
                      }
                    >
                      <Icon name={bookmarks.includes(story.id) ? "check" : "bookmark"} />
                    </button>
                  </div>
                  <h3>{story.title}</h3>
                  <p>{story.excerpt}</p>
                  <div className="story-footer">
                    <span>{story.source}</span>
                    <span>
                      <Icon name="clock" size={14} /> {story.time}
                    </span>
                  </div>
                </div>
              </article>
            ))}
          </div>

          {filteredStories.length === 0 && (
            <div className="empty-state">
              <p>No stories match this search yet.</p>
              <button
                onClick={() => {
                  setQuery("");
                  setActiveTopic("All stories");
                }}
              >
                Clear filters
              </button>
            </div>
          )}

          {!showAll && filteredStories.length > 0 && (
            <button className="load-button" onClick={() => setShowAll(true)}>
              View more stories <Icon name="arrow" />
            </button>
          )}
        </section>

        </>}
      </main>

      <footer id="about">
        <a className="brand footer-brand" href="#">
          <span className="brand-mark">
            <i />
            <i />
            <i />
          </span>
          SIGNAL<span className="brand-dot">.</span>
        </a>
        <p>Global technology intelligence for curious minds.</p>
        <div className="footer-links">
          <a href="#latest">Stories</a>
          <a href="#topics">Topics</a>
          <a href="#saved">Saved</a>
          <a href="#">Privacy</a>
        </div>
        <small>© 2025 Signal Intelligence</small>
      </footer>
      {aboutOpen && <AboutModal onClose={() => setAboutOpen(false)} />}
      {authOpen && <AuthModal mode={authMode} onClose={() => setAuthOpen(false)} onSuccess={completeAuth} />}
    </div>
  );
}
