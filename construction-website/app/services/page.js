import Image from "next/image"
import Link from "next/link"
import { Bricolage_Grotesque } from "next/font/google"

const display = Bricolage_Grotesque({
  subsets: ["latin"],
  display: "swap",
})

// Spans make a 6-column bento: wide + narrow on the first row, narrow + wide on the second
const services = [
  {
    title: "Design-build and turnkey",
    description:
      "Handling a project from initial blueprint and 3D visualization all the way to final handover.",
    image: "/images/services/turnkey-construction.jpg",
    alt: "Architect reviewing 3D building blueprints and site plans",
    span: "lg:col-span-4",
  },
  {
    title: "Residential and commercial building",
    description:
      "Constructing individual homes, multi-story apartments, and business complexes.",
    image: "/images/services/residental-construction.jpg",
    alt: "Modern reinforced concrete building under construction",
    span: "lg:col-span-2",
  },
  {
    title: "Renovation and remodeling",
    description:
      "Upgrading old structures, interior finishing, RCC work, and wall plastering.",
    image: "/images/services/renovation-construction.jpg",
    alt: "Before and after home interior remodeling project",
    span: "lg:col-span-2",
  },
  {
    title: "Specialized works",
    description:
      "Waterproofing, electrical wiring, plumbing, and tile and marble fitting.",
    image: "/images/services/waterproofing-construction.jpg",
    alt: "Technician applying waterproof coating and installing floor tiles",
    span: "lg:col-span-4",
  },
]

const blueprint =
  "bg-[linear-gradient(rgba(255,255,255,0.06)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.06)_1px,transparent_1px)] bg-[size:56px_56px]"

export default function ServiceList() {
  return (
    <section
      id="services"
      className="bg-[#f7f6f2] py-20 sm:py-24 lg:py-28"
    >
      <div className="mx-auto max-w-7xl px-5 sm:px-8 lg:px-10">
        {/* Heading */}
        <div className="mb-12 grid gap-6 lg:mb-16 lg:grid-cols-12 lg:items-end lg:gap-16">
          <h2
            className={`${display.className} text-4xl font-semibold leading-[1.05] tracking-tight text-[#142638] sm:text-5xl lg:col-span-7 lg:text-6xl`}
          >
            Building with purpose. Crafting to last.
          </h2>
          <p className="max-w-lg text-base leading-8 text-[#55616c] lg:col-span-5 lg:pb-2">
            From the first concept to the finishing touches, we bring
            experience, care, and dependable workmanship to every stage of your
            project.
          </p>
        </div>

        {/* Services */}
        <div className="grid gap-5 lg:grid-cols-6">
          {services.map((service) => (
            <article
              key={service.title}
              className={`group relative isolate flex min-h-[360px] overflow-hidden rounded-2xl bg-[#142638] lg:min-h-[440px] ${service.span}`}
            >
              <Image
                src={service.image}
                alt={service.alt}
                fill
                sizes="(max-width: 1024px) 100vw, (min-width: 1024px) 66vw"
                className="-z-20 object-cover motion-safe:transition-transform motion-safe:duration-700 motion-safe:group-hover:scale-105"
              />
              <div className="absolute inset-0 -z-10 bg-gradient-to-t from-[#101f2d]/90 via-[#142638]/35 to-transparent" />
              <div className="mt-auto p-6 sm:p-8">
                <h3
                  className={`${display.className} text-2xl font-semibold tracking-tight text-white sm:text-3xl`}
                >
                  {service.title}
                </h3>
                <p className="mt-3 max-w-md text-sm leading-7 text-white/75">
                  {service.description}
                </p>
              </div>
            </article>
          ))}
        </div>

        {/* Call to action */}
        <div className="relative isolate mt-14 overflow-hidden rounded-3xl bg-[#142638] px-7 py-10 text-white sm:px-12 sm:py-12">
          <div
            aria-hidden="true"
            className={`absolute inset-0 -z-10 ${blueprint} [mask-image:linear-gradient(to_left,black,transparent_70%)]`}
          />
          <div className="flex flex-col gap-6 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h3
                className={`${display.className} text-2xl font-semibold tracking-tight sm:text-4xl`}
              >
                Have a project in mind?
              </h3>
              <p className="mt-2 text-base text-white/70">
                Let’s build something meaningful together.
              </p>
            </div>
            <Link
              href="/contact"
              className="inline-flex min-h-12 w-fit shrink-0 items-center justify-center rounded-full bg-[#d6a64b] px-7 text-sm font-bold text-[#142638] transition-colors hover:bg-[#e5b85f] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white focus-visible:ring-offset-2 focus-visible:ring-offset-[#142638]"
            >
              Discuss your project
            </Link>
          </div>
        </div>
      </div>
    </section>
  )
}