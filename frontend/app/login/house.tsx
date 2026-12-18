// The drawing uses fixed coordinates so server and client render identical details.
function Cypress({ x, y, height }: { x: number; y: number; height: number }) {
  return (
    <g transform={`translate(${x},${y}) scale(${height / 300})`}>
      <path
        fill="#253e32"
        d="M-4 0v-33Q-35-38-19-144Q-14-254 0-300Q13-282 21-135Q34-40 4-33V0Z"
      />
      {Array.from({ length: 180 }, (_, i) => {
        const t = i / 180;
        const a = Math.sin(i * 78.35);
        const w = Math.sin(t * 2.65) * 21;
        return (
          <ellipse
            key={i}
            cx={(a * w).toFixed(2)}
            cy={-290 + t * 246}
            rx={2 + t * 5}
            ry={6 + t * 9}
            fill={a < -0.2 ? "#667351" : a < 0.2 ? "#425440" : "#1e392f"}
            opacity={(0.38 + 0.28 * Math.cos(i * 11)).toFixed(2)}
          />
        );
      })}
    </g>
  );
}

// Keep the complete facade in the shorter mobile header. The left side
// extends the garden to leave clear sky behind the wordmark.
function Landscape() {
  return (
    <svg
      className="block h-auto w-full md:hidden"
      aria-hidden="true"
      viewBox="0 0 1440 900"
    >
      <rect width="1440" height="900" fill="url(#sky)" />
      <circle cx="1190" cy="244" r="157" fill="#fff3d6" />
      <path
        fill="#a7b4a5"
        d="M0 416 135 343 240 380 435 302 605 380 850 340 1440 408V790H0Z"
      />
      <path fill="#879a87" d="M0 521 185 444 402 504 715 407 905 598V795H0Z" />
      <path fill="#d7b993" d="M0 597 727 560V808H0Z" />
      <path fill="#f6e5c6" d="M0 597 727 560V583L0 615Z" />
      <path fill="#b19c81" d="M0 680 727 754V792H0Z" />
      <use href="#villa" x="720" />
      <Cypress x={706} y={767} height={395} />
      <Cypress x={624} y={767} height={287} />
      <Cypress x={105} y={768} height={448} />
      <Cypress x={185} y={768} height={316} />
      <path
        fill="#526646"
        d="M0 670Q96 608 213 695Q309 644 410 724Q510 675 581 710Q708 656 830 770H0Z"
      />
      <path
        fill="#304b37"
        d="M0 684Q158 646 268 749Q389 698 476 754Q650 695 824 783H0Z"
      />
      <path fill="url(#water)" d="M0 801 728 808 1440 790V900H0Z" />
      <use
        href="#villa"
        transform="matrix(1 -.064 0 -1 720 1626)"
        opacity=".28"
      />
      {Array.from({ length: 110 }, (_, i) => (
        <rect
          key={i}
          x={(i * 233) % 1440}
          y={816 + i * 0.76}
          width={24 + ((i * 17) % 90)}
          height="2"
          fill="#dfedc8"
          opacity=".34"
        />
      ))}
      <path fill="#19362c" d="M0 691Q161 714 218 900H0Z" />
      <rect
        width="1440"
        height="900"
        filter="url(#grain)"
        opacity=".22"
        style={{ mixBlendMode: "multiply" }}
      />
    </svg>
  );
}

export default function House() {
  return (
    <>
      <svg
        className="absolute inset-0 -z-10 size-0 md:size-full"
        aria-hidden="true"
        viewBox="0 0 720 960"
        preserveAspectRatio="xMidYMid slice"
      >
        <defs>
          <linearGradient id="sky" x2="0" y2="1">
            <stop stopColor="#b9cec9" />
            <stop offset=".62" stopColor="#f7e6c9" />
          </linearGradient>
          <linearGradient id="water" x2=".1" y2="1">
            <stop stopColor="#80a59c" />
            <stop offset="1" stopColor="#2e625f" />
          </linearGradient>
          <linearGradient id="glass">
            <stop stopColor="#263b36" />
            <stop offset=".48" stopColor="#596354" />
            <stop offset="1" stopColor="#1a2b28" />
          </linearGradient>
          <pattern
            id="slats"
            width="7"
            height="10"
            patternUnits="userSpaceOnUse"
          >
            <rect width="7" height="10" fill="#673c24" />
            <rect width="3.8" height="10" fill="#b86d3e" />
            <rect width="1" height="10" fill="#e2a86a" />
          </pattern>
          <pattern
            id="panel"
            width="100"
            height="78"
            patternUnits="userSpaceOnUse"
            patternTransform="skewY(-12)"
          >
            <rect
              width="100"
              height="78"
              fill="none"
              stroke="#998469"
              strokeWidth=".65"
            />
            {[8, 92].map((x) =>
              [9, 69].map((y) => (
                <circle key={x + y} cx={x} cy={y} r="1.4" fill="#90785e" />
              )),
            )}
          </pattern>
          <filter id="grain">
            <feTurbulence
              type="fractalNoise"
              baseFrequency=".64"
              numOctaves="3"
              stitchTiles="stitch"
            />
          </filter>
          <g id="villa">
            <path
              fill="#a59e85"
              d="M0 545L89 477 147 490 255 444 330 473 546 440 720 516V770H0Z"
            />
            <Cypress x={675} y={690} height={352} />
            <Cypress x={630} y={690} height={281} />
            <path fill="#24352f" d="M-10 533H740V760H-10Z" />
            <path fill="url(#slats)" d="M-10 563H279V751H-10Z" />
            <path fill="url(#glass)" d="M275 570H621V749H275Z" />
            <path
              fill="#acb19b"
              opacity=".3"
              d="M293 611L580 656 580 705 498 674 441 690 402 665 293 710Z"
            />
            {[286, 343, 400, 457, 514, 571, 616].map((x) => (
              <path
                key={x}
                stroke="#131f1c"
                strokeWidth="5"
                d={`M${x} 570V750`}
              />
            ))}
            <path fill="#aa8363" d="M585 627L730 615V759L585 748Z" />
            <path fill="#f7dab0" d="M585 631L730 626V733L585 693Z" />
            <path
              fill="#453b2a"
              opacity=".55"
              d="M0 546L720 557V647L418 624 94 700 0 666Z"
            />
            <path fill="#f7e7c9" d="M133 580L232 568V757L133 762Z" />
            <path fill="#998671" d="M232 568L269 579V750L232 757Z" />
            <path fill="#aba08a" d="M133 580L232 568V717L133 647Z" />
            <path
              fill="#503e2c"
              d="M0 592L430 568 720 590 589 631 286 607 0 639Z"
            />
            <path fill="#f6e5c6" d="M-10 419L438 323V588L-10 634Z" />
            <path
              fill="url(#panel)"
              opacity=".45"
              d="M-10 419L438 323V588L-10 634Z"
            />
            <path fill="#b19c81" d="M438 323L601 383V606L438 588Z" />
            <path fill="#7b6752" d="M601 383L736 428V618L601 606Z" />
            <path fill="#304039" d="M601 399L736 443V593L601 580Z" />
            <path fill="url(#slats)" d="M625 409L736 443V593L625 583Z" />
            <path
              fill="#132620"
              opacity=".55"
              d="M601 399L736 443V537L601 490Z"
            />
            <path fill="#775438" d="M-10 464L370 391V540L-10 589Z" />
            <path fill="#314039" d="M-10 464L370 391 321 427 -10 488Z" />
            <path fill="url(#glass)" d="M-10 486L321 427V546L-10 589Z" />
            <path fill="#b1b592" opacity=".24" d="M0 533L321 476V546L0 589Z" />
            {[28, 80, 132, 184, 236, 288, 320].map((x) => (
              <path
                key={x}
                stroke="#192b27"
                strokeWidth="5"
                d={`M${x} ${484 - x * 0.177}v${101 + x * 0.051}`}
              />
            ))}
            <path fill="url(#slats)" d="M-5 463L205 422V561L-5 589Z" />
            <path
              fill="#382918"
              opacity=".36"
              d="M-5 463L205 422V460L-5 539Z"
            />
            <path fill="#ffedca" d="M-10 634L438 588 438 593 -10 640Z" />
            <path fill="#e7c9a1" d="M0 756L436 731 725 750V808H0Z" />
            <path
              fill="#947c61"
              d="M0 757L436 732 725 750 725 754 443 744 0 772Z"
            />
            <path fill="#fff0cf" d="M270 774L728 758V774L282 789Z" />
            <path fill="#8d7155" d="M282 789L728 774V781L282 796Z" />
            <Cypress x={86} y={765} height={470} />
            <Cypress x={28} y={765} height={357} />
            <Cypress x={120} y={764} height={263} />
            {Array.from({ length: 145 }, (_, i) => (
              <circle
                key={i}
                cx={i * 2 - 20}
                cy={Math.round(
                  763 - Math.abs(Math.sin(i * 47)) * (64 - i * 0.48),
                )}
                r={Math.round(12 + 7 * Math.sin(i * 17))}
                fill={["#314b37", "#637050", "#233b2e", "#7b804f"][i % 4]}
              />
            ))}
          </g>
        </defs>
        <path fill="url(#sky)" d="M0 0H720V960H0Z" />
        <circle cx="512" cy="271" r="111" fill="#fff3d6" />
        <path
          fill="#a7b4a5"
          d="M0 417L84 365 176 390 255 365 300 384 435 369 610 368 720 298V591H0Z"
        />
        <path
          fill="none"
          stroke="#445851"
          strokeWidth="1.6"
          d="M246 228q10-2 15 4q3-8 13-10M297 209q6 0 11 4q2-6 10-7M281 249q5-1 9 3q2-5 9-6"
        />
        <use href="#villa" />
        <path fill="url(#water)" d="M0 813L720 790V960H0Z" />
        <use
          href="#villa"
          transform="matrix(1 -.064 0 -1 0 1626)"
          opacity=".3"
        />
        {Array.from({ length: 165 }, (_, i) => (
          <rect
            key={i}
            x={((i * 233) % 750) - 25}
            y={816 + i * 0.91}
            height={i % 3 === 0 ? 1.5 : 0.6}
            width={Math.round(10 + 40 * Math.abs(Math.sin(i * 7)))}
            fill={i % 3 ? "#dfedc8" : "#183c34"}
            opacity=".31"
          />
        ))}
        <path
          fill="#19362c"
          d="M0 740Q80 766 118 832Q111 782 95 761Q160 810 150 911Q182 859 236 835Q162 921 171 960H0Z"
        />
        <path
          fill="#324e38"
          d="M0 960V781Q65 809 81 908Q93 876 126 846L108 917Q150 882 199 893L117 958Z"
        />
        <rect
          width="720"
          height="960"
          filter="url(#grain)"
          opacity=".22"
          style={{ mixBlendMode: "multiply" }}
        />
      </svg>
      <Landscape />
    </>
  );
}

