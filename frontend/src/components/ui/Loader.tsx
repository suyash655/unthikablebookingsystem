"use client";

export function BouncingBallLoader() {
  return (
    <div className="loader-bounce">
      <style jsx>{`
        .loader-bounce {
          position: relative;
          width: 120px;
          height: 90px;
          margin: 0 auto;
        }
        .loader-bounce:before {
          content: "";
          position: absolute;
          bottom: 30px;
          left: 50px;
          height: 30px;
          width: 30px;
          border-radius: 50%;
          background: #E8A33B;
          animation: loading-bounce 0.5s ease-in-out infinite alternate;
        }
        .loader-bounce:after {
          content: "";
          position: absolute;
          right: 0;
          top: 0;
          height: 7px;
          width: 45px;
          border-radius: 4px;
          box-shadow: 0 5px 0 #ddd, -35px 50px 0 #ddd, -70px 95px 0 #ddd;
          animation: loading-step 1s ease-in-out infinite;
        }
        @keyframes loading-bounce {
          0% {
            transform: scale(1, 0.7);
          }
          40% {
            transform: scale(0.8, 1.2);
          }
          60% {
            transform: scale(1, 1);
          }
          100% {
            bottom: 140px;
          }
        }
        @keyframes loading-step {
          0% {
            box-shadow: 0 10px 0 rgba(0, 0, 0, 0), 0 10px 0 #ddd, -35px 50px 0 #ddd, -70px 90px 0 #ddd;
          }
          100% {
            box-shadow: 0 10px 0 #ddd, -35px 50px 0 #ddd, -70px 90px 0 #ddd, -70px 90px 0 rgba(0, 0, 0, 0);
          }
        }
      `}</style>
    </div>
  );
}

export function CapybaraLoader() {
  return (
    <div className="capybaraloader">
      <div className="capybara">
        <div className="capyhead">
          <div className="capyear">
            <div className="capyear2"></div>
          </div>
          <div className="capyear">
            <div className="capyear2"></div>
          </div>
          <div className="capyeye"></div>
          <div className="capyeye"></div>
          <div className="capymouth">
            <div className="capylips"></div>
            <div className="capylips"></div>
          </div>
        </div>
        <div className="capy"></div>
        <div className="capyleg">
          <div className="capyleg2"></div>
          <div className="capyleg2"></div>
        </div>
      </div>
      <div className="loader">
        <div className="loaderline"></div>
      </div>
      
      <style jsx>{`
        .capybaraloader {
          width: 14em;
          height: 10em;
          position: relative;
          z-index: 1;
          --color: rgb(204, 125, 45);
          --color2: rgb(83, 56, 28);
          transform: scale(0.75);
        }
        .capybara {
          width: 100%;
          height: 7.5em;
          position: relative;
          z-index: 1;
        }
        .loader {
          width: 100%;
          height: 2.5em;
          position: relative;
          z-index: 1;
          overflow: hidden;
        }
        .capy {
          width: 85%;
          height: 100%;
          background: linear-gradient(var(--color), 90%, var(--color2));
          border-radius: 45%;
          position: relative;
          z-index: 1;
          animation: movebody 1s linear infinite;
        }
        .capyhead {
          width: 7.5em;
          height: 7em;
          bottom: 0em;
          right: 0em;
          position: absolute;
          background-color: var(--color);
          z-index: 3;
          border-radius: 3.5em;
          box-shadow: -1em 0em var(--color2);
          animation: movebody 1s linear infinite;
        }
        .capyear {
          width: 2em;
          height: 2em;
          background: linear-gradient(-45deg, var(--color), 90%, var(--color2));
          top: 0em;
          left: 0em;
          border-radius: 100%;
          position: absolute;
          overflow: hidden;
          z-index: 3;
        }
        .capyear:nth-child(2) {
          left: 5em;
          background: linear-gradient(25deg, var(--color), 90%, var(--color2));
        }
        .capyear2 {
          width: 100%;
          height: 1em;
          background-color: var(--color2);
          bottom: 0em;
          left: 0.5em;
          border-radius: 100%;
          position: absolute;
          transform: rotate(-45deg);
        }
        .capymouth {
          width: 3.5em;
          height: 2em;
          background-color: var(--color2);
          position: absolute;
          bottom: 0em;
          left: 2.5em;
          border-radius: 50%;
          display: flex;
          justify-content: space-around;
          align-items: center;
          padding: 0.5em;
        }
        .capylips {
          width: 0.25em;
          height: 0.75em;
          border-radius: 100%;
          transform: rotate(-45deg);
          background-color: var(--color);
        }
        .capylips:nth-child(2) {
          transform: rotate(45deg);
        }
        .capyeye {
          width: 2em;
          height: 0.5em;
          background-color: var(--color2);
          position: absolute;
          bottom: 3.5em;
          left: 1.5em;
          border-radius: 5em;
          transform: rotate(45deg);
        }
        .capyeye:nth-child(4) {
          transform: rotate(-45deg);
          left: 5.5em;
          width: 1.75em;
        }
        .capyleg {
          width: 6em;
          height: 5em;
          bottom: 0em;
          left: 0em;
          position: absolute;
          background: linear-gradient(var(--color), 95%, var(--color2));
          z-index: 2;
          border-radius: 2em;
          animation: movebody 1s linear infinite;
        }
        .capyleg2 {
          width: 1.75em;
          height: 3em;
          bottom: 0em;
          left: 3.25em;
          position: absolute;
          background: linear-gradient(var(--color), 80%, var(--color2));
          z-index: 2;
          border-radius: 0.75em;
          box-shadow: inset 0em -0.5em var(--color2);
          animation: moveleg 1s linear infinite;
        }
        .capyleg2:nth-child(3) {
          width: 1.25em;
          left: 0.5em;
          height: 2em;
          animation: moveleg2 1s linear infinite 0.075s;
        }
        @keyframes moveleg {
          0% {
            transform: rotate(-45deg) translateX(-5%);
          }
          50% {
            transform: rotate(45deg) translateX(5%);
          }
          100% {
            transform: rotate(-45deg) translateX(-5%);
          }
        }
        @keyframes moveleg2 {
          0% {
            transform: rotate(45deg);
          }
          50% {
            transform: rotate(-45deg);
          }
          100% {
            transform: rotate(45deg);
          }
        }
        @keyframes movebody {
          0% {
            transform: translateX(0%);
          }
          50% {
            transform: translateX(2%);
          }
          100% {
            transform: translateX(0%);
          }
        }
        .loaderline {
          width: 50em;
          height: 0.5em;
          border-top: 0.5em dashed var(--color2);
          animation: moveline 10s linear infinite;
        }
        @keyframes moveline {
          0% {
            transform: translateX(0%);
            opacity: 0%;
          }
          5% {
            opacity: 100%;
          }
          95% {
            opacity: 100%;
          }
          100% {
            opacity: 0%;
            transform: translateX(-70%);
          }
        }
      `}</style>
    </div>
  );
}

export function TicketSpinLoader() {
  return (
    <div className="ticket-loader">
      <div className="ticket">
        <div className="ticket-stub"></div>
        <div className="ticket-main">
          <div className="ticket-hole"></div>
          <div className="ticket-hole"></div>
          <div className="ticket-hole"></div>
        </div>
      </div>
      
      <style jsx>{`
        .ticket-loader {
          display: flex;
          justify-content: center;
          align-items: center;
          height: 100px;
        }
        .ticket {
          width: 80px;
          height: 50px;
          position: relative;
          animation: ticket-float 2s ease-in-out infinite;
        }
        .ticket-main {
          width: 100%;
          height: 100%;
          background: linear-gradient(135deg, #E8A33B 0%, #D4921F 100%);
          border-radius: 8px;
          position: relative;
          box-shadow: 0 4px 20px rgba(232, 163, 59, 0.4);
          display: flex;
          justify-content: space-around;
          align-items: center;
          padding: 0 10px;
        }
        .ticket-hole {
          width: 8px;
          height: 8px;
          background: white;
          border-radius: 50%;
        }
        .ticket-stub {
          position: absolute;
          right: -5px;
          top: 50%;
          transform: translateY(-50%);
          width: 10px;
          height: 40px;
          background: linear-gradient(135deg, #D4921F 0%, #C17D0F 100%);
          border-radius: 0 4px 4px 0;
        }
        @keyframes ticket-float {
          0%, 100% {
            transform: translateY(0) rotate(-5deg);
          }
          50% {
            transform: translateY(-20px) rotate(5deg);
          }
        }
      `}</style>
    </div>
  );
}

export function PopcornLoader() {
  return (
    <div className="popcorn-loader">
      <div className="popcorn-container">
        <div className="popcorn"></div>
        <div className="popcorn"></div>
        <div className="popcorn"></div>
        <div className="bucket"></div>
      </div>
      
      <style jsx>{`
        .popcorn-loader {
          display: flex;
          justify-content: center;
          align-items: center;
          height: 100px;
        }
        .popcorn-container {
          position: relative;
          width: 60px;
          height: 80px;
        }
        .bucket {
          position: absolute;
          bottom: 0;
          left: 50%;
          transform: translateX(-50%);
          width: 50px;
          height: 40px;
          background: linear-gradient(to bottom, #ff4444, #cc0000);
          border-radius: 0 0 8px 8px;
          border: 3px solid white;
          box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        }
        .bucket::before {
          content: '';
          position: absolute;
          top: -8px;
          left: -3px;
          right: -3px;
          height: 8px;
          background: white;
          border-radius: 4px 4px 0 0;
        }
        .popcorn {
          position: absolute;
          width: 12px;
          height: 12px;
          background: #FFF8DC;
          border-radius: 50% 50% 40% 40%;
          animation: pop 1.5s ease-in-out infinite;
        }
        .popcorn:nth-child(1) {
          left: 15px;
          animation-delay: 0s;
        }
        .popcorn:nth-child(2) {
          left: 25px;
          animation-delay: 0.5s;
        }
        .popcorn:nth-child(3) {
          left: 35px;
          animation-delay: 1s;
        }
        @keyframes pop {
          0% {
            bottom: 35px;
            opacity: 0;
            transform: scale(0);
          }
          10% {
            opacity: 1;
            transform: scale(1) rotate(0deg);
          }
          90% {
            opacity: 1;
            transform: scale(1.2) rotate(360deg);
          }
          100% {
            bottom: 80px;
            opacity: 0;
            transform: scale(0) rotate(360deg);
          }
        }
      `}</style>
    </div>
  );
}

export function FilmReelLoader() {
  return (
    <div className="film-reel-loader">
      <div className="reel"></div>
      <div className="reel"></div>
      
      <style jsx>{`
        .film-reel-loader {
          display: flex;
          gap: 20px;
          justify-content: center;
          align-items: center;
          height: 100px;
        }
        .reel {
          width: 60px;
          height: 60px;
          border: 6px solid #333;
          border-radius: 50%;
          position: relative;
          animation: spin 2s linear infinite;
        }
        .reel::before,
        .reel::after {
          content: '';
          position: absolute;
          width: 8px;
          height: 8px;
          background: #333;
          border-radius: 50%;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
        }
        .reel::before {
          width: 20px;
          height: 20px;
          border: 3px solid #333;
          background: transparent;
        }
        .reel:nth-child(2) {
          animation-direction: reverse;
          animation-delay: 0.3s;
        }
        @keyframes spin {
          from {
            transform: rotate(0deg);
          }
          to {
            transform: rotate(360deg);
          }
        }
      `}</style>
    </div>
  );
}