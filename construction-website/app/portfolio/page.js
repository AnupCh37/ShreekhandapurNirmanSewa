"use client"

import dynamic from "next/dynamic"
import Image from "next/image"
import Link from "next/link"
import { Bricolage_Grotesque } from "next/font/google"

const display = Bricolage_Grotesque({
  subsets: ["latin"],
  display: "swap",
})

const PortfolioMap = dynamic(() => import("../../components/PortfolioMap"), {
  ssr: false,
  loading: () => (
    <div className="flex h-[450px] w-full items-center justify-center rounded-2xl bg-[#ece9e1] text-[#65707a]">
      <span className="animate-pulse">Loading Nepal map…</span>
    </div>
  ),
})

const portfolioProjects = [
  {
    id: 1,
    title: "Mayadevi Rural Municipality Main Office Building",
    description:
      "Construction of the Mayadevi Rural Municipality main administrative office, featuring a multi-storey institutional building, modern exterior finishes, landscaped surroundings, and a landscaped fountain area.",
    image: "/images/portfolio/mayadevi-rural-municipality.jpg",
    imageAlt: "Mayadevi Rural Municipality main office building, Nepal",
  },
  {
    id: 2,
    title: "Inland Revenue Department (IRD) Office, Hetauda",
    description:
      "Construction of the Inland Revenue Department office in Hetauda, featuring a multi-storey institutional structure, durable exterior finishes, and secure boundary facilities.",
    image: "/images/portfolio/ird-office-hetauda.jpg",
    imageAlt: "Inland Revenue Department office building in Hetauda, Nepal",
  },
  {
    id: 3,
    title: "Commission for the Investigation of Abuse of Authority Office",
    description:
      "Government office construction featuring a multi-storey institutional building, durable exterior finishes, and a functional administrative layout.",
    image: "/images/portfolio/ciaa-office.jpg",
    imageAlt:
      "Commission for the Investigation of Abuse of Authority office building",
  },
  {
    id: 4,
    title: "Government Office Building, Butwal",
    description:
      "Construction of a multi-storey government office building featuring durable structural work, modern exterior finishing, and secure boundary facilities.",
    image: "/images/portfolio/government-office-butwal.jpg",
    imageAlt: "Government office building in the Butwal-Bhairahawa area, Nepal",
  },
  {
    id: 5,
    title: "Transport Management Office, Pokhara",
    description:
      "Construction of a government transport management office in Pokhara, designed to provide functional administrative facilities and accessible public service spaces.",
    image: "/images/portfolio/transport-office-pokhara.jpg",
    imageAlt: "Transport Management Office building in Pokhara, Nepal",
  },
  {
    id: 6,
    title: "Postal Directorate, Surkhet",
    description:
      "Construction of the Postal Directorate office in Birendranagar, Surkhet, providing a functional and durable workspace for government postal administration and public services.",
    image: "/images/portfolio/postal-directorate-surkhet.jpg",
    imageAlt: "Postal Directorate government office building in Surkhet, Nepal",
  },
]

const blueprint =
  "bg-[linear-gradient(rgba(255,255,255,0.06)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.06)_1px,transparent_1px)] bg-[size:56px_56px]"

const focusRing =
  "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d6a64b] focus-visible:ring-offset-2"

export default function PortfolioPage() {
  return (
    <main className="bg-[#f7f6f2] text-[#172536]">
      {/* Hero */}
      <section className="relative isolate overflow-hidden bg-[#142638] px-5 py-20 text-white sm:px-8 sm:py-28 lg:px-10">
        <div
          aria-hidden="true"
          className={`absolute inset-0 -z-10 ${blueprint} [mask-image:linear-gradient(to_bottom_left,black,transparent_70%)]`}
        />
        <div className="mx-auto max-w-7xl">
          <h1
            className={`${display.className} max-w-4xl text-4xl font-semibold leading-[1.04] tracking-tight sm:text-6xl lg:text-7xl`}
          >
            Building across Nepal, one project at a time.
          </h1>
          <p className="mt-6 max-w-xl text-base leading-8 text-white/70">
            Explore our project locations and discover the construction
            services and expertise behind every build.
          </p>
        </div>
      </section>

      {/* Map */}
      <section className="mx-auto max-w-7xl px-5 py-16 sm:px-8 sm:py-20 lg:px-10">
        <div className="mb-8 grid gap-4 lg:grid-cols-12 lg:items-end lg:gap-16">
          <h2
            className={`${display.className} text-3xl font-semibold tracking-tight text-[#142638] sm:text-5xl lg:col-span-7`}
          >
            Our projects across Nepal
          </h2>
          <p className="max-w-lg text-base leading-7 text-[#55616c] lg:col-span-5 lg:pb-1">
            Select a pin to explore the projects we have delivered across
            different regions.
          </p>
        </div>
        <div className="overflow-hidden rounded-3xl border border-[#e7e2d8] bg-white p-2 shadow-[0_24px_60px_-40px_rgba(20,38,56,0.45)] sm:p-3">
          <PortfolioMap />
        </div>
      </section>

      {/* Projects */}
      <section className="bg-white py-20 sm:py-24 lg:py-28">
        <div className="mx-auto max-w-7xl px-5 sm:px-8 lg:px-10">
          <div className="mb-14 grid gap-6 lg:mb-20 lg:grid-cols-12 lg:items-end lg:gap-16">
            <h2
              className={`${display.className} text-4xl font-semibold leading-[1.05] tracking-tight text-[#142638] sm:text-5xl lg:col-span-7 lg:text-6xl`}
            >
              Government buildings made to last.
            </h2>
            <p className="max-w-lg text-base leading-8 text-[#55616c] lg:col-span-5 lg:pb-2">
              A look at the government buildings and infrastructure projects
              that reflect our commitment to quality, reliability, and lasting
              construction.
            </p>
          </div>

          <ul className="flex flex-col gap-16 lg:gap-24">
            {portfolioProjects.map((project, index) => {
              const flipped = index % 2 === 1
              return (
                <li
                  key={project.id}
                  className="grid items-center gap-6 lg:grid-cols-12 lg:gap-16"
                >
                  <div
                    className={`group relative aspect-[4/3] overflow-hidden rounded-2xl bg-[#e9e6de] lg:col-span-7 ${
                      flipped ? "lg:order-2" : ""
                    }`}
                  >
                    <Image
                      src={project.image}
                      alt={project.imageAlt}
                      fill
                      sizes="(max-width: 1024px) 100vw, 58vw"
                      className="object-cover motion-safe:transition-transform motion-safe:duration-700 motion-safe:group-hover:scale-105"
                    />
                  </div>
                  <div
                    className={`lg:col-span-5 ${flipped ? "lg:order-1" : ""}`}
                  >
                    <h3
                      className={`${display.className} text-2xl font-semibold leading-snug tracking-tight text-[#142638] sm:text-3xl`}
                    >
                      {project.title}
                    </h3>
                    <p className="mt-4 max-w-md text-base leading-8 text-[#55616c]">
                      {project.description}
                    </p>
                    <Link
                      href="/contact"
                      className={`mt-6 inline-block rounded-sm border-b-2 border-[#d6a64b] pb-1 text-sm font-bold text-[#142638] transition-colors hover:text-[#a87525] ${focusRing}`}
                    >
                      Discuss a similar project
                    </Link>
                  </div>
                </li>
              )
            })}
          </ul>
        </div>
      </section>

      {/* Call to action */}
      <section className="px-5 py-20 sm:px-8 sm:py-24 lg:px-10">
        <div className="mx-auto flex max-w-7xl flex-col gap-8 rounded-3xl bg-[#d6a64b] p-8 text-[#142638] sm:p-12 lg:flex-row lg:items-center lg:justify-between lg:p-16">
          <div className="max-w-2xl">
            <h2
              className={`${display.className} text-3xl font-semibold leading-tight tracking-tight sm:text-5xl`}
            >
              Have a project in mind?
            </h2>
            <p className="mt-4 max-w-lg text-base leading-7 text-[#142638]/80">
              Tell us what you are planning. Our team would be happy to discuss
              how we can help bring your project to life.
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