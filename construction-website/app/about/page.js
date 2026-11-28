import Image from "next/image"
import Link from "next/link"
import { Bricolage_Grotesque } from "next/font/google"

const display = Bricolage_Grotesque({
  subsets: ["latin"],
  display: "swap",
})

const team = [
  {
    name: "Matrika Chaulagain",
    role: "Managing Director (MD)",
    bio: "Over 20 years of leadership and hands-on experience in civil engineering and large-scale construction.",
    image: "/images/team/Matrika-Chaulagain.png",
  },
  {
    name: "Uddhav Chaulagain",
    role: "Director of Projects",
    bio: "Over 10 years of experience overseeing infrastructure execution, site safety, and project delivery.",
    image: "/images/team/Uddhav-Chaulagain.png",
  },
  {
    name: "Er. Anu Chaulagain",
    role: "Project Manager (PM)",
    bio: "Civil Engineer with over 2 years of experience in project planning, quality assurance, and site coordination.",
    image: "/images/team/Anu-Chaulagain.png",
  },
]

const stats = [
  { label: "Years of experience", value: "20+" },
  { label: "Projects completed", value: "50+" },
  { label: "Safety compliance", value: "100%" },
  { label: "Client satisfaction", value: "98%" },
]

const icons = {
  quality: (
    <>
      <path d="M6 3h12l4 6-10 13L2 9Z" />
      <path d="M11 3 8 9l4 13 4-13-3-6" />
      <path d="M2 9h20" />
    </>
  ),
  time: (
    <>
      <circle cx="12" cy="12" r="10" />
      <path d="M12 6v6l4 2" />
    </>
  ),
  safety: (
    <>
      <path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z" />
      <path d="m9 12 2 2 4-4" />
    </>
  ),
}

const values = [
  {
    icon: "quality",
    title: "Quality craftsmanship",
    description:
      "We use tested materials and strict engineering standards to build durable structures that stand the test of time.",
  },
  {
    icon: "time",
    title: "On-time delivery",
    description:
      "Disciplined project management and clear milestones ensure your project stays on schedule and within budget.",
  },
  {
    icon: "safety",
    title: "Safety and integrity",
    description:
      "Transparent pricing, honest communication, and rigorous on-site safety protocols across every build.",
  },
]

const blueprint =
  "bg-[linear-gradient(rgba(255,255,255,0.05)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.05)_1px,transparent_1px)] bg-[size:56px_56px]"

const focusRing =
  "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d6a64b] focus-visible:ring-offset-2"

function Icon({ name, className = "" }) {
  return (
    <svg
      width="26"
      height="26"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className={className}
    >
      {icons[name]}
    </svg>
  )
}

export default function AboutPage() {
  return (
    <main className="bg-[#f7f6f2] text-[#172536]">
      <style>{`
        @keyframes sns-rise {
          from { opacity: 0; transform: translateY(24px); }
          to { opacity: 1; transform: translateY(0); }
        }
        @media (prefers-reduced-motion: no-preference) {
          .sns-rise { animation: sns-rise 0.9s cubic-bezier(0.2, 0.7, 0.2, 1) both; }
          .sns-rise-2 { animation-delay: 0.12s; }
          .sns-rise-3 { animation-delay: 0.24s; }
        }
      `}</style>

      {/* Hero */}
      <section className="relative isolate flex min-h-[92vh] flex-col justify-end overflow-hidden bg-[#0e1b29] text-white">
        <Image
          src="/images/services/residental-construction.jpg"
          alt="Residential construction project"
          fill
          priority
          sizes="100vw"
          className="-z-30 object-cover"
        />
        <div className="absolute inset-0 -z-20 bg-gradient-to-t from-[#0e1b29] via-[#0e1b29]/70 to-[#0e1b29]/30" />
        <div className="absolute -left-40 top-10 -z-10 h-[32rem] w-[32rem] rounded-full bg-[#d6a64b]/25 blur-[120px]" />
        <div
          aria-hidden="true"
          className={`absolute inset-0 -z-10 ${blueprint} [mask-image:linear-gradient(to_bottom,black,transparent_80%)]`}
        />

        <div className="mx-auto w-full max-w-7xl px-5 pb-10 pt-32 sm:px-8 lg:px-10">
          <div className="sns-rise inline-flex items-center gap-2.5 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-sm font-medium text-white/90 backdrop-blur-md">
            <span className="relative flex h-2 w-2">
              <span className="absolute inline-flex h-full w-full rounded-full bg-[#e5b85f] opacity-60 motion-safe:animate-ping" />
              <span className="relative inline-flex h-2 w-2 rounded-full bg-[#e5b85f]" />
            </span>
            Civil engineering across Nepal
          </div>

          <h1
            className={`${display.className} sns-rise sns-rise-2 mt-6 max-w-5xl text-5xl font-semibold leading-[0.98] tracking-tight sm:text-7xl lg:text-[7rem]`}
          >
            Building today.
            <span className="block bg-gradient-to-r from-[#f6dd9f] via-[#e5b85f] to-[#c4943c] bg-clip-text text-transparent">
              Strengthening tomorrow.
            </span>
          </h1>

          <div className="sns-rise sns-rise-3 mt-8 flex flex-col gap-8 lg:flex-row lg:items-end lg:justify-between">
            <p className="max-w-xl text-base leading-8 text-white/75 sm:text-lg">
              For over two decades, we have delivered reliable civil
              engineering, residential, and commercial construction projects
              across Nepal, combining experienced leadership with modern
              engineering practices.
            </p>
            <Link
              href="/portfolio"
              className={`inline-flex min-h-14 w-fit items-center justify-center rounded-full bg-[#d6a64b] px-9 text-base font-bold text-[#142638] shadow-[0_10px_40px_-8px_rgba(214,166,75,0.6)] transition hover:bg-[#e5b85f] ${focusRing} focus-visible:ring-offset-[#0e1b29]`}
            >
              Explore our projects
            </Link>
          </div>

          {/* Glass stats */}
          <dl className="sns-rise sns-rise-3 mt-14 grid grid-cols-2 gap-3 md:grid-cols-4">
            {stats.map((stat) => (
              <div
                key={stat.label}
                className="rounded-2xl border border-white/15 bg-white/10 p-5 backdrop-blur-xl sm:p-6"
              >
                <dd
                  className={`${display.className} text-3xl font-semibold tracking-tight sm:text-5xl`}
                >
                  {stat.value}
                </dd>
                <dt className="mt-1 text-sm text-white/65">{stat.label}</dt>
              </div>
            ))}
          </dl>
        </div>
      </section>

      {/* Story */}
      <section className="mx-auto grid max-w-7xl items-center gap-14 px-5 py-24 sm:px-8 lg:grid-cols-2 lg:gap-20 lg:px-10 lg:py-32">
        <div className="relative grid grid-cols-5 gap-4">
          <div className="relative col-span-3 aspect-[3/4] overflow-hidden rounded-3xl bg-[#e9e6de] shadow-[0_30px_60px_-30px_rgba(20,38,56,0.5)]">
            <Image
              src="/images/services/turnkey-construction.jpg"
              alt="Architect reviewing building blueprints"
              fill
              sizes="(max-width: 1024px) 60vw, 30vw"
              className="object-cover"
            />
          </div>
          <div className="relative col-span-2 mt-16 aspect-[3/5] overflow-hidden rounded-3xl bg-[#e9e6de] shadow-[0_30px_60px_-30px_rgba(20,38,56,0.5)]">
            <Image
              src="/images/services/renovation-construction.jpg"
              alt="Interior remodeling project"
              fill
              sizes="(max-width: 1024px) 40vw, 20vw"
              className="object-cover"
            />
          </div>
          <div className="absolute -z-10 -bottom-10 -left-10 h-64 w-64 rounded-full bg-[#d6a64b]/25 blur-3xl" />
        </div>

        <div>
          <h2
            className={`${display.className} text-4xl font-semibold leading-[1.05] tracking-tight text-[#142638] sm:text-6xl`}
          >
            Driven by engineering excellence.
          </h2>
          <p className="mt-7 max-w-xl text-lg leading-9 text-[#55616c]">
            Shreekhandapur Nirman Sewa was founded with a clear mission: to
            bring dependable execution, structural integrity, and transparent
            project management to every construction site. From initial
            planning to final handover, our team works closely with clients to
            turn blueprints into lasting landmarks.
          </p>
          <Link
            href="/portfolio"
            className={`mt-9 inline-flex min-h-12 items-center justify-center rounded-full bg-[#142638] px-7 text-sm font-bold text-white transition-colors hover:bg-[#29445a] ${focusRing}`}
          >
            Discover our work
          </Link>
        </div>
      </section>

      {/* Values */}
      <section className="px-5 pb-24 sm:px-8 lg:px-10 lg:pb-32">
        <div className="mx-auto max-w-7xl">
          <h2
            className={`${display.className} max-w-2xl text-4xl font-semibold tracking-tight text-[#142638] sm:text-6xl`}
          >
            How we work
          </h2>

          <div className="mt-12 grid gap-5 md:grid-cols-2">
            {values.map((item, i) => {
              const featured = i === 0
              return (
                <article
                  key={item.title}
                  className={`relative isolate overflow-hidden rounded-3xl p-8 sm:p-10 ${
                    featured
                      ? "bg-[#142638] text-white md:col-span-2 md:p-14"
                      : "border border-[#e7e2d8] bg-white text-[#142638] shadow-[0_20px_50px_-35px_rgba(20,38,56,0.4)]"
                  }`}
                >
                  {featured && (
                    <>
                      <div
                        aria-hidden="true"
                        className="absolute -right-24 -top-24 -z-10 h-80 w-80 rounded-full bg-[#d6a64b]/30 blur-[90px]"
                      />
                      <div
                        aria-hidden="true"
                        className={`absolute inset-0 -z-10 ${blueprint} [mask-image:linear-gradient(to_left,black,transparent_60%)]`}
                      />
                    </>
                  )}
                  <span
                    className={`flex h-14 w-14 items-center justify-center rounded-2xl ${
                      featured
                        ? "bg-gradient-to-br from-[#f0cf85] to-[#c4943c] text-[#142638]"
                        : "bg-[#142638] text-[#e5b85f]"
                    }`}
                  >
                    <Icon name={item.icon} />
                  </span>
                  <h3
                    className={`${display.className} mt-8 font-semibold tracking-tight ${
                      featured ? "text-3xl sm:text-5xl" : "text-2xl sm:text-3xl"
                    }`}
                  >
                    {item.title}
                  </h3>
                  <p
                    className={`mt-4 max-w-xl text-base leading-8 ${
                      featured ? "text-white/70" : "text-[#55616c]"
                    }`}
                  >
                    {item.description}
                  </p>
                </article>
              )
            })}
          </div>
        </div>
      </section>

      {/* Leadership */}
      <section className="bg-white px-5 py-24 sm:px-8 lg:px-10 lg:py-32">
        <div className="mx-auto max-w-7xl">
          <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
            <h2
              className={`${display.className} text-4xl font-semibold tracking-tight text-[#142638] sm:text-6xl`}
            >
              Meet our leadership
            </h2>
            <p className="max-w-md text-base leading-7 text-[#55616c]">
              Experienced directors and civil engineers dedicated to precision,
              safety, and client trust.
            </p>
          </div>

          <ul className="mt-14 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
            {team.map((member) => (
              <li key={member.name} className="group">
                <div className="relative aspect-[4/5] overflow-hidden rounded-3xl bg-[#e9e6de]">
                  <Image
                    src={member.image}
                    alt={member.name}
                    fill
                    sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw"
                    className="object-cover object-top motion-safe:transition-transform motion-safe:duration-700 motion-safe:group-hover:scale-105"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-[#0e1b29]/60 via-transparent to-transparent" />
                  <div className="absolute inset-x-3 bottom-3 rounded-2xl border border-white/25 bg-white/15 p-4 text-white backdrop-blur-xl sm:p-5">
                    <h3
                      className={`${display.className} text-xl font-semibold tracking-tight sm:text-2xl`}
                    >
                      {member.name}
                    </h3>
                    <p className="mt-0.5 text-sm text-white/85">{member.role}</p>
                  </div>
                </div>
                <p className="mt-5 max-w-sm px-1 text-sm leading-7 text-[#55616c]">
                  {member.bio}
                </p>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* Call to action */}
      <section className="px-5 py-20 sm:px-8 sm:py-24 lg:px-10">
        <div className="relative isolate mx-auto max-w-7xl overflow-hidden rounded-[2rem] bg-gradient-to-br from-[#e5b85f] via-[#d6a64b] to-[#b88732] p-10 text-[#142638] sm:p-16 lg:p-20">
          <div
            aria-hidden="true"
            className="absolute -right-20 -top-20 -z-10 h-96 w-96 rounded-full bg-white/30 blur-3xl"
          />
          <h2
            className={`${display.className} max-w-3xl text-4xl font-semibold leading-[1.05] tracking-tight sm:text-6xl`}
          >
            Ready to start your next construction project?
          </h2>
          <p className="mt-5 max-w-lg text-lg leading-8 text-[#142638]/80">
            Get in touch with our engineering team for consultations and
            estimates.
          </p>
          <div className="mt-9 flex flex-col gap-3 sm:flex-row">
            <Link
              href="/contact"
              className="inline-flex min-h-14 items-center justify-center rounded-full bg-[#142638] px-9 text-base font-bold text-white transition-colors hover:bg-[#0e1b29] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#142638] focus-visible:ring-offset-2 focus-visible:ring-offset-[#d6a64b]"
            >
              Contact our team
            </Link>
            <Link
              href="/portfolio"
              className="inline-flex min-h-14 items-center justify-center rounded-full border border-[#142638]/30 px-9 text-base font-semibold text-[#142638] transition-colors hover:bg-[#142638]/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#142638] focus-visible:ring-offset-2 focus-visible:ring-offset-[#d6a64b]"
            >
              See our projects
            </Link>
          </div>
        </div>
      </section>
    </main>
  )
}