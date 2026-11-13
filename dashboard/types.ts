/**
 * Response contract for the Team Cost Service.
 * Money fields are decimal strings so cents survive the trip over JSON.
 */

export interface EmployeeCost {
  employeeId: string;
  name: string;
  country: string;
  currency: string;
  baseSalary: string;
  employerContributions: string;
  benefits: string;
  platformFee: string;
  totalCost: string;
}

export interface TeamCosts {
  teamId: string;
  teamName: string;
  employeeCount: number;
  employees: EmployeeCost[];
  totalCost: string;
}
