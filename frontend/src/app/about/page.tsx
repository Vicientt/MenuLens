import { Button, Card, PageShell, SectionTitle } from "@/components/ui";

export default function AboutPage() {
  return (
    <PageShell title="About MenuLens">
      <div className="grid gap-5">
        <section className="relative overflow-hidden rounded-[var(--radius-lg)] border border-accent/35 bg-gradient-to-br from-accent/20 via-surface-solid/90 to-success/10 p-6 shadow-[0_8px_40px_rgba(10,132,255,0.12)] sm:p-8">
          <div
            className="pointer-events-none absolute -right-16 -top-16 h-48 w-48 rounded-full bg-accent/20 blur-3xl"
            aria-hidden="true"
          />
          <p className="text-xs font-semibold uppercase tracking-[0.2em] text-accent">
            Our aim
          </p>
          <h2 className="apple-display mt-3 text-2xl leading-tight text-foreground sm:text-3xl">
            Decide what to order —{" "}
            <span className="bg-gradient-to-r from-accent to-success bg-clip-text text-transparent">
              even when menus hide calories
            </span>
          </h2>
          <p className="mt-4 max-w-xl text-[15px] leading-relaxed text-foreground/90 sm:text-base">
            MenuLens reads restaurant menus, estimates calorie ranges, and ranks dishes for
            your goal — whether you&apos;re{" "}
            <span className="font-medium text-accent">cutting</span>, on a{" "}
            <span className="font-medium text-accent">budget</span>, or chasing{" "}
            <span className="font-medium text-success">high protein</span>.
          </p>
        </section>

        <Card>
          <SectionTitle>How to use it</SectionTitle>
          <ol className="mt-3 list-decimal space-y-2.5 pl-5 text-[15px] leading-relaxed text-muted">
            <li>
              <strong className="font-medium text-foreground">Search</strong> for a
              restaurant by state, city, and name.
            </li>
            <li>
              If the menu is not in our system yet,{" "}
              <strong className="font-medium text-foreground">upload photos</strong> of
              the menu and confirm the items.
            </li>
            <li>
              <strong className="font-medium text-foreground">Log in</strong> to save
              favorites and get personalized recommendations.
            </li>
            <li>
              Choose your <strong className="font-medium text-foreground">goal</strong>{" "}
              (and calorie or budget limits when needed) to see a suggested order and top
              picks by course.
            </li>
          </ol>
        </Card>

        <Card>
          <SectionTitle>Good to know</SectionTitle>
          <ul className="mt-3 list-disc space-y-2 pl-5 text-[15px] leading-relaxed text-muted">
            <li>Calorie figures are estimates (ranges), not exact labels.</li>
            <li>Recommendations require an account so we can save your favorites.</li>
            <li>Menus are shared — once uploaded, others can use them too.</li>
          </ul>
        </Card>

        <div className="grid gap-4 pt-1">
          <Button href="/search">Search restaurants</Button>
          <p className="rounded-[var(--radius-sm)] border border-accent/25 bg-accent/10 px-4 py-3 text-sm text-foreground/90">
            To get recommendations, you need to{" "}
            <span className="font-medium text-accent">log in</span>.
          </p>
        </div>
      </div>
    </PageShell>
  );
}
