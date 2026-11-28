"use client";

import { useState } from "react";

const contactDetails = [
  {
    label: "Email",
    value: "shreekhandapurnirmansewa@gmail.com",
    href: "mailto:shreekhandapurnirmansewa@gmail.com",
    icon: "✉",
    note: "Send us your project details",
  },
  {
    label: "Phone",
    value: "+977 985-1094124",
    href: "tel:+9779851094124",
    icon: "↗",
    note: "Speak directly with our team",
  },
  {
    label: "Location",
    value: "Kavrepalanchowk, Nepal",
    href: null,
    icon: "⌖",
    note: "Proudly serving projects across Nepal",
  },
];

const services = [
  "Residential Construction",
  "Commercial Building",
  "Renovation & Remodeling",
  "Architectural & Interior Design",
  "Civil & Infrastructure",
  "Other / Custom",
];

const initialFormData = {
  name: "",
  email: "",
  service: "Residential Construction",
  message: "",
};

export default function ContactPage() {
  const [formData, setFormData] = useState(initialFormData);
  const [submitted, setSubmitted] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // Connect an API route, email service, or Formspree here to deliver messages.
    setSubmitted(true);
  };

  return (
    <main className="overflow-hidden bg-[#f7f6f2] text-[#172536]">
      {/* Hero */}
      <section className="relative isolate overflow-hidden bg-[#142638] px-6 pb-20 pt-20 text-white sm:px-8 sm:pb-24 sm:pt-24">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 -z-10 opacity-[0.12]"
          style={{
            backgroundImage:
              "linear-gradient(rgba(255,255,255,.22) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.22) 1px, transparent 1px)",
            backgroundSize: "56px 56px",
            maskImage: "linear-gradient(to right, black, transparent 85%)",
          }}
        />
        <div className="absolute -right-32 -top-40 -z-10 h-[32rem] w-[32rem] rounded-full border border-white/10" />
        <div className="absolute -right-16 -top-24 -z-10 h-[24rem] w-[24rem] rounded-full border border-[#d6a64b]/25" />
        <div className="absolute -right-2 -top-8 -z-10 h-[16rem] w-[16rem] rounded-full border border-white/10" />

        <div className="mx-auto grid max-w-7xl items-end gap-12 lg:grid-cols-[1fr_auto]">
          <div className="max-w-3xl">
            <p className="mb-6 inline-flex items-center gap-3 rounded-full border border-white/15 bg-white/[0.06] px-4 py-2 text-[11px] font-bold uppercase tracking-[0.22em] text-[#e5b85f] backdrop-blur">
              <span className="h-2 w-2 rounded-full bg-[#e5b85f] shadow-[0_0_12px_rgba(229,184,95,.8)]" />
              Contact our team
            </p>
            <h1 className="text-4xl font-semibold leading-[1.08] tracking-tight sm:text-5xl lg:text-7xl">
              Let’s make your
              <span className="block text-[#e5b85f]"> next project happen.</span>
            </h1>
            <p className="mt-7 max-w-2xl text-base leading-8 text-slate-300 sm:text-lg">
              Whether you are planning a new building, improving an existing
              space, or developing infrastructure, we would be glad to hear
              what you have in mind.
            </p>
          </div>

          <div className="hidden min-w-52 border-l border-white/15 pl-8 pb-2 lg:block">
            <p className="text-4xl font-semibold text-white">01<span className="text-[#d6a64b]">.</span></p>
            <p className="mt-2 text-xs font-semibold uppercase tracking-[0.18em] text-slate-400">
              Tell us about it
            </p>
            <p className="mt-3 max-w-40 text-sm leading-6 text-slate-300">
              Start a conversation with Shreekhandapur Nirman Sewa.
            </p>
          </div>
        </div>

        <div className="absolute bottom-0 left-0 h-px w-full bg-gradient-to-r from-transparent via-[#d6a64b]/80 to-transparent" />
      </section>

      {/* Contact content */}
      <section className="relative px-6 py-14 sm:px-8 sm:py-20">
        <div className="mx-auto max-w-7xl">
          <div className="mb-10 flex flex-col gap-3">
            <p className="text-xs font-bold uppercase tracking-[0.22em] text-[#b78631]">
              We’re easy to reach
            </p>
            <h2 className="text-3xl font-semibold tracking-tight text-[#142638] sm:text-4xl">
              Let’s start with a conversation.
            </h2>
          </div>

          <div className="grid items-start gap-7 lg:grid-cols-[0.82fr_1.45fr] lg:gap-8">
            {/* Contact details */}
            <aside className="relative overflow-hidden rounded-[1.75rem] bg-[#142638] p-7 text-white shadow-[0_24px_60px_rgba(20,38,56,0.14)] sm:p-9">
              <div className="absolute -right-20 -top-20 h-64 w-64 rounded-full border border-white/10" />
              <div className="absolute -right-8 -top-8 h-40 w-40 rounded-full border border-[#d6a64b]/20" />

              <div className="relative">
                <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#e5b85f]">
                  Contact information
                </p>
                <h3 className="mt-4 text-2xl font-semibold tracking-tight sm:text-3xl">
                  We’re here to help.
                </h3>
                <p className="mt-4 max-w-sm text-sm leading-7 text-slate-300">
                  Have a question or need an estimate? Reach out through any
                  of the channels below.
                </p>

                <div className="mt-10 space-y-7">
                  {contactDetails.map((detail) => (
                    <div key={detail.label} className="group flex items-start gap-4">
                      <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl border border-white/10 bg-white/[0.07] text-xl text-[#e5b85f] transition duration-300 group-hover:border-[#d6a64b]/50 group-hover:bg-[#d6a64b]/10">
                        {detail.icon}
                      </span>
                      <div className="min-w-0 pt-0.5">
                        <p className="text-[10px] font-bold uppercase tracking-[0.18em] text-slate-400">
                          {detail.label}
                        </p>
                        {detail.href ? (
                          <a
                            href={detail.href}
                            className="mt-1 block break-words text-sm font-semibold text-white transition hover:text-[#e5b85f]"
                          >
                            {detail.value}
                          </a>
                        ) : (
                          <p className="mt-1 text-sm font-semibold text-white">
                            {detail.value}
                          </p>
                        )}
                        <p className="mt-1 text-xs leading-5 text-slate-400">
                          {detail.note}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="mt-10 border-t border-white/15 pt-7">
                  <p className="text-[10px] font-bold uppercase tracking-[0.18em] text-slate-400">
                    Connect with us
                  </p>
                  <div className="mt-4 flex flex-wrap gap-2">
                    {[
                      ["Twitter", "https://twitter.com"],
                      ["GitHub", "https://github.com/AnupCh37"],
                      ["Facebook", "https://facebook.com"],
                    ].map(([label, href]) => (
                      <a
                        key={label}
                        href={href}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="rounded-full border border-white/15 px-4 py-2 text-xs font-semibold text-slate-200 transition hover:border-[#d6a64b] hover:bg-[#d6a64b]/10 hover:text-[#e5b85f]"
                      >
                        {label}
                      </a>
                    ))}
                  </div>
                </div>

                <p className="mt-10 text-xs leading-6 text-slate-400">
                  Shreekhandapur Nirman Sewa
                  <span className="mx-2 text-[#d6a64b]">•</span>
                  Built on experience. Driven by trust.
                </p>
              </div>
            </aside>

            {/* Form */}
            <div className="rounded-[1.75rem] border border-[#e8e3d9] bg-white p-7 shadow-[0_24px_65px_rgba(20,38,56,0.06)] sm:p-9 lg:p-11">
              {submitted ? (
                <div className="flex min-h-[500px] flex-col items-center justify-center py-12 text-center">
                  <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-emerald-50 text-3xl font-semibold text-emerald-600">
                    ✓
                  </div>
                  <p className="mt-7 text-xs font-bold uppercase tracking-[0.2em] text-[#b7832d]">
                    Demo confirmation
                  </p>
                  <h2 className="mt-3 text-3xl font-semibold tracking-tight text-[#172536]">
                    Thank you!
                  </h2>
                  <p className="mt-4 max-w-md text-sm leading-7 text-slate-600">
                    Your form has been submitted in this demo. Connect an email
                    service or API route to deliver messages to your team.
                  </p>
                  <button
                    type="button"
                    onClick={() => {
                      setSubmitted(false);
                      setFormData(initialFormData);
                    }}
                    className="mt-8 rounded-full bg-[#142638] px-6 py-3 text-sm font-bold text-white transition hover:bg-[#20394e]"
                  >
                    Send another message
                  </button>
                </div>
              ) : (
                <>
                  <div className="mb-9">
                    <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#b7832d]">
                      Project enquiry
                    </p>
                    <h2 className="mt-3 text-2xl font-semibold tracking-tight text-[#172536] sm:text-3xl">
                      Tell us what you’re planning.
                    </h2>
                    <p className="mt-3 text-sm leading-7 text-slate-500">
                      Share a few details and our team can better understand
                      how to help.
                    </p>
                  </div>

                  <form onSubmit={handleSubmit} className="space-y-6">
                    <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
                      <div>
                        <label htmlFor="name" className="mb-2 block text-xs font-bold text-[#26384a]">
                          Your name <span className="text-[#b7832d]">*</span>
                        </label>
                        <input
                          type="text"
                          id="name"
                          name="name"
                          required
                          value={formData.name}
                          onChange={handleChange}
                          placeholder="Enter your full name"
                          className="w-full rounded-xl border border-[#e5e2da] bg-[#faf9f6] px-4 py-3.5 text-sm text-[#172536] outline-none transition placeholder:text-slate-400 hover:border-[#c9c1b2] focus:border-[#c39342] focus:bg-white focus:ring-4 focus:ring-[#d6a64b]/10"
                        />
                      </div>
                      <div>
                        <label htmlFor="email" className="mb-2 block text-xs font-bold text-[#26384a]">
                          Email address <span className="text-[#b7832d]">*</span>
                        </label>
                        <input
                          type="email"
                          id="email"
                          name="email"
                          required
                          value={formData.email}
                          onChange={handleChange}
                          placeholder="you@example.com"
                          className="w-full rounded-xl border border-[#e5e2da] bg-[#faf9f6] px-4 py-3.5 text-sm text-[#172536] outline-none transition placeholder:text-slate-400 hover:border-[#c9c1b2] focus:border-[#c39342] focus:bg-white focus:ring-4 focus:ring-[#d6a64b]/10"
                        />
                      </div>
                    </div>

                    <div>
                      <label htmlFor="service" className="mb-2 block text-xs font-bold text-[#26384a]">
                        What do you need help with?
                      </label>
                      <select
                        id="service"
                        name="service"
                        value={formData.service}
                        onChange={handleChange}
                        className="w-full appearance-none rounded-xl border border-[#e5e2da] bg-[#faf9f6] px-4 py-3.5 text-sm text-[#172536] outline-none transition hover:border-[#c9c1b2] focus:border-[#c39342] focus:bg-white focus:ring-4 focus:ring-[#d6a64b]/10"
                      >
                        {services.map((service) => (
                          <option key={service} value={service}>
                            {service}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label htmlFor="message" className="mb-2 block text-xs font-bold text-[#26384a]">
                        Tell us about your project{" "}
                        <span className="text-[#b7832d]">*</span>
                      </label>
                      <textarea
                        id="message"
                        name="message"
                        rows={5}
                        required
                        value={formData.message}
                        onChange={handleChange}
                        placeholder="Project location, requirements, approximate timeline..."
                        className="w-full resize-y rounded-xl border border-[#e5e2da] bg-[#faf9f6] px-4 py-3.5 text-sm leading-6 text-[#172536] outline-none transition placeholder:text-slate-400 hover:border-[#c9c1b2] focus:border-[#c39342] focus:bg-white focus:ring-4 focus:ring-[#d6a64b]/10"
                      />
                    </div>

                    <div className="flex flex-col gap-4 border-t border-[#eee9df] pt-6 sm:flex-row sm:items-center sm:justify-between">
                      <p className="text-xs leading-5 text-slate-400">
                        Fields marked with * are required.
                      </p>
                      <button
                        type="submit"
                        className="group inline-flex w-full items-center justify-center gap-3 rounded-full bg-[#d6a64b] px-7 py-4 text-sm font-bold text-[#172536] shadow-lg shadow-[#d6a64b]/15 transition duration-300 hover:-translate-y-0.5 hover:bg-[#e7bd70] sm:w-auto"
                      >
                        Send enquiry
                        <span aria-hidden="true" className="text-lg transition-transform group-hover:translate-x-1">
                          →
                        </span>
                      </button>
                    </div>
                  </form>
                </>
              )}
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
