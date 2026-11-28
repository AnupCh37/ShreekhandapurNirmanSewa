import Image from "next/image"
import Link from "next/link"
import { Bricolage_Grotesque } from "next/font/google"

const display = Bricolage_Grotesque({
  subsets: ["latin"],
  display: "swap",
})

const highlights = [
  { value: "20+", label: "Years of experience" },
  { value: "50+", label: "Projects completed" },
  { value: "100%", label: "Commitment to safety" },
  { value: "98%", label: "Client satisfaction" },
]

const services = [
  {
    title: "Design-build and turnkey",
    description:
      "From early concepts and 3D visualization to construction and final handover.",
    image: "/images/services/turnkey-construction.jpg",
    featured: true,
  },
  {
    title: "Residential and commercial",
    description:
      "Thoughtfully built homes, apartments, and business spaces made to last.",
    image: "/images/services/residental-construction.jpg",
  },
  {
    title: "Renovation and remodeling",
    description:
      "Giving existing spaces a new life through careful upgrades and finishing.",
    image: "/images/services/renovation-construction.jpg",
  },
]

const icons = {
  quality: (
    <>
      <path d="M6 3h12l4 6-10 13L2 9Z" />
      <path d="M11 3 8 9l4 13 4-13-3-6" />
      <path d="M2 9h20" />
    </>
  ),
  needs: <path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z" />,
  safety: (
    <>
      <path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z" />
      <path d="m9 12 2 2 4-4" />
    </>
  ),
}

const principles = [
  {
    icon: "quality",
    title: "Quality in every detail",
    description:
      "We focus on sound workmanship, considered materials, and finishes that stand the test of time.",
  },
  {
    icon: "needs",
    title: "Built around your needs",
    description:
      "Clear communication and practical planning keep your goals at the centre of every decision.",
  },
  {
    icon: "safety",
    title: "Safety comes first",
    description:
      "We value responsible site practices and a safe working environment throughout the project.",
  },
]

// Faint blueprint grid used as a recurring motif on navy surfaces
const blueprint =
  "bg-[linear-gradient(rgba(255,255,255,0.06)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.06)_1px,transparent_1px)] bg-[size:56px_56px]"

const focusRing =
  "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d6a64b] focus-visible:ring-offset-2"

export default function Home() {
  return (
    <main className="bg-[#f7f6f2] text-[#172536]">
      {/* Hero */}
      <section className="relative isolate overflow-hidden bg-[#142638] text-white">
        <Image
          src="/images/services/residental-construction.jpg"
          alt="Residential construction project by Shreekhandapur Nirman Sewa"
          fill
          priority
          sizes="100vw"
          className="-z-30 object-cover"
        />
        <div className="absolute inset-0 -z-20 bg-gradient-to-t from-[#142638] via-[#142638]/80 to-[#142638]/40 md:bg-gradient-to-r md:from-[#142638] md:via-[#142638]/85 md:to-[#142638]/20" />
        <div
          className={`absolute inset-0 -z-10 ${blueprint} [mask-image:linear-gradient(to_right,black,transparent_75%)]`}
        />

        <div className="mx-auto flex min-h-[640px] max-w-7xl items-end px-5 pb-16 pt-28 sm:px-8 md:items-center md:pb-24 lg:min-h-[740px] lg:px-10">
          <div className="max-w-3xl">
            <h1
              className={`${display.className} text-4xl font-semibold leading-[1.03] tracking-tight sm:text-6xl lg:text-7xl`}
            >
              We build more than structures. We build trust.
            </h1>
            <p className="mt-6 max-w-xl text-base leading-8 text-white/75">
              From the first sketch to the final handover, we bring your
              construction vision to life with thoughtful planning, dependable
              workmanship, and a commitment to quality.
            </p>
            <div className="mt-9 flex flex-col gap-3 sm:flex-row">
              <Link
                href="/contact"
                className={`inline-flex min-h-12 items-center justify-center rounded-full bg-[#d6a64b] px-7 text-sm font-bold text-[#142638] transition-colors hover:bg-[#e5b85f] ${focusRing} focus-visible:ring-offset-[#142638]`}
              >
                Start your project
              </Link>
              <Link
                href="/services"
                className={`inline-flex min-h-12 items-center justify-center rounded-full border border-white/30 px-7 text-sm font-semibold text-white transition-colors hover:border-white hover:bg-white/10 ${focusRing} focus-visible:ring-offset-[#142638]`}
              >
                Explore our services
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Intro + figures */}
      <section className="mx-auto grid max-w-7xl gap-14 px-5 py-20 sm:px-8 lg:grid-cols-12 lg:gap-16 lg:px-10 lg:py-28">
        <div className="lg:col-span-7">
          <h2
            className={`${display.className} text-3xl font-semibold leading-tight tracking-tight text-[#142638] sm:text-5xl`}
          >
            A trusted partner for every build.
          </h2>
          <p className="mt-6 max-w-xl text-base leading-8 text-[#55616c]">
            At Shreekhandapur Nirman Sewa, we believe every successful project
            starts with listening. We work to understand your goals, plan with
            care, and deliver spaces that balance function, durability, and
            thoughtful design.
          </p>
          <Link
            href="/about"
            className={`mt-8 inline-block rounded-sm border-b-2 border-[#d6a64b] pb-1 text-sm font-bold text-[#142638] transition-colors hover:text-[#a87525] ${focusRing}`}
          >
            Discover our story
          </Link>
        </div>

        <dl className="grid grid-cols-2 gap-x-8 gap-y-10 lg:col-span-5">
          {highlights.map((item) => (
            <div key={item.label} className="border-t-2 border-[#142638] pt-4">
              <dt className="order-2 mt-1 text-sm text-[#55616c]">
                {item.label}
              </dt>
              <dd
                className={`${display.className} order-1 text-4xl font-semibold tracking-tight text-[#142638] sm:text-5xl`}
              >
                {item.value}
              </dd>
            </div>
          ))}
        </dl>
      </section>

      {/* Services */}
      <section className="bg-white py-20 sm:py-24">
        <div className="mx-auto max-w-7xl px-5 sm:px-8 lg:px-10">
          <div className="mb-10 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
            <h2
              className={`${display.className} text-3xl font-semibold tracking-tight text-[#142638] sm:text-5xl`}
            >
              Our expertise
            </h2>
            <Link
              href="/services"
              className={`w-fit rounded-sm border-b-2 border-[#d6a64b] pb-1 text-sm font-bold text-[#142638] transition-colors hover:text-[#a87525] ${focusRing}`}
            >
              View all services
            </Link>
          </div>

          <div className="grid gap-5 lg:grid-cols-3 lg:grid-rows-2">
            {services.map((service) => (
              <Link
                key={service.title}
                href="/services"
                className={`group relative isolate flex overflow-hidden rounded-2xl bg-[#142638] ${focusRing} ${
                  service.featured
                    ? "min-h-[420px] lg:col-span-2 lg:row-span-2 lg:min-h-[580px]"
                    : "min-h-[280px]"
                }`}
              >
                <Image
                  src={service.image}
                  alt=""
                  fill
                  sizes={
                    service.featured
                      ? "(max-width: 1024px) 100vw, 66vw"
                      : "(max-width: 1024px) 100vw, 33vw"
                  }
                  className="-z-20 object-cover motion-safe:transition-transform motion-safe:duration-700 motion-safe:group-hover:scale-105"
                />
                <div className="absolute inset-0 -z-10 bg-gradient-to-t from-[#101f2d]/90 via-[#142638]/30 to-transparent" />
                <div className="mt-auto p-6 sm:p-8">
                  <h3
                    className={`${display.className} font-semibold tracking-tight text-white ${
                      service.featured ? "text-3xl sm:text-4xl" : "text-2xl"
                    }`}
                  >
                    {service.title}
                  </h3>
                  <p className="mt-3 max-w-md text-sm leading-7 text-white/75">
                    {service.description}
                  </p>
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Principles */}
      <section className="relative isolate overflow-hidden bg-[#142638] py-20 text-white sm:py-24 lg:py-28">
        <div
          className={`absolute inset-0 -z-10 ${blueprint} [mask-image:linear-gradient(to_bottom_left,black,transparent_60%)]`}
        />
        <div className="mx-auto grid max-w-7xl gap-12 px-5 sm:px-8 lg:grid-cols-12 lg:gap-16 lg:px-10">
          <h2
            className={`${display.className} text-3xl font-semibold leading-tight tracking-tight sm:text-5xl lg:col-span-5`}
          >
            Good construction is built on good principles.
          </h2>
          <ul className="lg:col-span-7">
            {principles.map((item) => (
              <li
                key={item.title}
                className="flex gap-5 border-t border-white/15 py-8 first:border-t-0 first:pt-0 sm:gap-7"
              >
                <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[#d6a64b]/15 text-[#e5b85f]">
                  <svg
                    width="24"
                    height="24"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="1.75"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    aria-hidden="true"
                  >
                    {icons[item.icon]}
                  </svg>
                </span>
                <div>
                  <h3
                    className={`${display.className} text-xl font-semibold`}
                  >
                    {item.title}
                  </h3>
                  <p className="mt-2 max-w-md text-sm leading-7 text-white/65">
                    {item.description}
                  </p>
                </div>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* Final CTA */}
      <section className="px-5 py-20 sm:px-8 sm:py-24 lg:px-10">
        <div className="mx-auto flex max-w-7xl flex-col gap-8 rounded-3xl bg-[#d6a64b] p-8 text-[#142638] sm:p-12 lg:flex-row lg:items-center lg:justify-between lg:p-16">
          <div className="max-w-2xl">
            <h2
              className={`${display.className} text-3xl font-semibold leading-tight tracking-tight sm:text-5xl`}
            >
              Ready to make your next project a reality?
            </h2>
            <p className="mt-4 max-w-lg text-base leading-7 text-[#142638]/80">
              Tell us what you have in mind. Let’s take the first step toward
              building it together.
            </p>
          </div>
          <Link
            href="/contact"
            className="inline-flex min-h-12 shrink-0 items-center justify-center rounded-full bg-[#142638] px-8 text-sm font-bold text-white transition-colors hover:bg-[#29445a] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#142638] focus-visible:ring-offset-2 focus-visible:ring-offset-[#d6a64b]"
          >
            Get in touch
          </Link>
        </div>
      </section>
    </main>
  )
}