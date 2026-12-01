import { Component } from "@angular/core";

@Component({
  selector: "app-root",
  template: `
    <nav class="navbar"><a href="/">Home</a></nav>
    <main>
      <h1>الجهة</h1>
      <div class="card"><h2 class="card-title">خدمة</h2><button class="btn btn-primary">ابدأ</button></div>
    </main>
  `,
  styles: [`.card { float: left; }`],
})
export class App {}
