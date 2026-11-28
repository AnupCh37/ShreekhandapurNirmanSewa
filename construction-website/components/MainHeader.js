"use client"

import { useEffect, useState } from "react"
import Image from "next/image"
import Link from "next/link"
import { usePathname } from "next/navigation"
import logo from "../public/images/logo.png"
import "./components.css"

const navigation = [
  { label: "Home", href: "/" },
  { label: "Services", href: "/services" },
  { label: "Portfolio", href: "/portfolio" },
  { label: "About", href: "/about" },
]

const contact = { label: "Contact us", href: "/contact" }

export default function MainHeader() {
  const pathname = usePathname()
  const [scrolled, setScrolled] = useState(false)
  const [open, setOpen] = useState(false)

  const isActive = (href) =>
    href === "/" ? pathname === "/" : pathname?.startsWith(href)

  // Compact the header once the page scrolls
  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8)
    onScroll()
    window.addEventListener("scroll", onScroll, { passive: true })
    return () => window.removeEventListener("scroll", onScroll)
  }, [])

  // Close the mobile menu on navigation
  useEffect(() => {
    setOpen(false)
  }, [pathname])

  // Close the mobile menu with Escape
  useEffect(() => {
    if (!open) return
    const onKey = (e) => e.key === "Escape" && setOpen(false)
    window.addEventListener("keydown", onKey)
    return () => window.removeEventListener("keydown", onKey)
  }, [open])

  return (
    <header
      className={`sticky top-0 z-50 w-full border-b backdrop-blur-xl transition-all duration-300 ${
        scrolled
          ? "border-[#e8e5de] bg-[#f7f6f2]/85 shadow-[0_8px_30px_rgba(20,38,56,0.08)]"
          : "border-transparent bg-[#f7f6f2]/95"
      }`}
    >
      <div
        className={`mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 transition-all duration-300 sm:px-6 lg:px-8 ${
          scrolled ? "py-2" : "py-3 md:py-4"
        }`}
      >
        {/* Brand */}
        <Link
          href="/"
          aria-label="Shreekhandapur Nirman Sewa home"
          className="group flex min-w-0 items-center gap-3 rounded-xl focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d6a64b] focus-visible:ring-offset-2"
        >
          <span
            className={`flex shrink-0 items-center justify-center overflow-hidden rounded-xl bg-white p-1.5 shadow-sm ring-1 ring-[#e8e5de] transition-all duration-300 group-hover:shadow-md ${
              scrolled ? "h-10 w-10" : "h-12 w-12 sm:h-14 sm:w-14"
            }`}
          >
            <Image
              src={logo}
              alt="Shreekhandapur Nirman Sewa logo"
              className="h-full w-full object-contain"
              priority
            />
          </span>
          <span className="min-w-0 leading-tight">
            <span className="block truncate text-base font-extrabold tracking-tight text-[#142638] sm:text-lg">
              Shreekhandapur
            </span>
            <span className="block text-xs font-medium tracking-wide text-[#b88732]">
              Nirman Sewa
            </span>
          </span>
        </Link>

        {/* Desktop navigation */}
        <nav aria-label="Main navigation" className="hidden md:block">
          <ul className="flex items-center gap-1 rounded-full bg-white/70 p-1 ring-1 ring-[#e8e5de]">
            {navigation.map((item) => {
              const active = isActive(item.href)
              return (
                <li key={item.href}>
                  <Link
                    href={item.href}
                    aria-current={active ? "page" : undefined}
                    className={`inline-flex rounded-full px-4 py-2 text-sm font-semibold transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d6a64b] focus-visible:ring-offset-2 ${
                      active
                        ? "bg-[#142638] text-white"
                        : "text-[#344354] hover:bg-[#142638]/8 hover:text-[#142638]"
                    }`}
                  >
                    {item.label}
                  </Link>
                </li>
              )
            })}
          </ul>
        </nav>

        <div className="flex items-center gap-2">
          {/* Desktop CTA */}
          <Link
            href={contact.href}
            className="hidden rounded-full bg-[#d6a64b] px-5 py-2.5 text-sm font-bold text-[#142638] shadow-sm transition duration-200 hover:bg-[#c4943c] hover:shadow-md focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#142638] focus-visible:ring-offset-2 md:inline-flex"
          >
            {contact.label}
          </Link>

          {/* Mobile menu button */}
          <button
            type="button"
            onClick={() => setOpen((v) => !v)}
            aria-expanded={open}
            aria-controls="mobile-menu"
            aria-label={open ? "Close menu" : "Open menu"}
            className="inline-flex h-11 w-11 items-center justify-center rounded-full bg-white text-[#142638] ring-1 ring-[#e8e5de] transition hover:bg-[#142638] hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d6a64b] focus-visible:ring-offset-2 md:hidden"
          >
            <svg
              width="20"
              height="20"
              viewBox="0 0 20 20"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              aria-hidden="true"
            >
              <path
                d="M3 6h14"
                className={`origin-center transition-transform duration-300 ${
                  open ? "translate-y-[4px] rotate-45" : ""
                }`}
              />
              <path
                d="M3 14h14"
                className={`origin-center transition-transform duration-300 ${
                  open ? "-translate-y-[4px] -rotate-45" : ""
                }`}
              />
            </svg>
          </button>
        </div>
      </div>

      {/* Mobile menu panel */}
      <div
        id="mobile-menu"
        className={`grid transition-[grid-template-rows] duration-300 ease-out md:hidden ${
          open ? "grid-rows-[1fr]" : "grid-rows-[0fr]"
        }`}
      >
        <div className="overflow-hidden">
          <nav
            aria-label="Mobile navigation"
            className="mx-auto max-w-7xl px-4 pb-5 pt-1 sm:px-6"
          >
            <ul className="flex flex-col gap-1">
              {navigation.map((item) => {
                const active = isActive(item.href)
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      tabIndex={open ? 0 : -1}
                      aria-current={active ? "page" : undefined}
                      className={`flex items-center justify-between rounded-xl px-4 py-3 text-base font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d6a64b] ${
                        active
                          ? "bg-[#142638] text-white"
                          : "text-[#344354] hover:bg-white"
                      }`}
                    >
                      {item.label}
                      {active && (
                        <span
                          className="h-2 w-2 rounded-full bg-[#d6a64b]"
                          aria-hidden="true"
                        />
                      )}
                    </Link>
                  </li>
                )
              })}
            </ul>
            <Link
              href={contact.href}
              tabIndex={open ? 0 : -1}
              className="mt-3 flex w-full items-center justify-center rounded-xl bg-[#d6a64b] px-4 py-3 text-base font-bold text-[#142638] transition hover:bg-[#c4943c] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#142638] focus-visible:ring-offset-2"
            >
              {contact.label}
            </Link>
          </nav>
        </div>
      </div>
    </header>
  )
}