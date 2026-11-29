import { Component, signal } from '@angular/core';

@Component({
  selector: 'app-root',
  imports: [],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  protected readonly siteName = '{{site_name}}';
  protected readonly year = new Date().getFullYear();
  /** Mobile menu of the dga header. Replaces assets/js/dga-header.js in Angular. */
  protected readonly menuOpen = signal(false);
  protected readonly services = [
    { title: 'خدمة أولى', text: 'وصف مختصر للخدمة وما يحتاجه المستفيد.' },
    { title: 'خدمة ثانية', text: 'وصف مختصر للخدمة وما يحتاجه المستفيد.' },
    { title: 'خدمة ثالثة', text: 'وصف مختصر للخدمة وما يحتاجه المستفيد.' }
  ];
}
