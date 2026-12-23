
const studentDetails = [
    { id: 101, name: "A", department: "CSE" },
    { id: 102, name: "B", department: "IT" },
    { id: 103, name: "C", department: "CSE" },
    { id: 104, name: "D", department: "IT" },
    { id: 105, name: "E", department: "CSE" }
];

const studentGrades = [
    { id: 101, marks: 85 },
    { id: 102, marks: 92 },
    { id: 103, marks: 45 },
    { id: 104, marks: 78 },
    { id: 105, marks: null }
];

const [firstStudent, secondStudent] = studentDetails;

const { name, department } = firstStudent;

console.log("First student:", name);
console.log("Department:", department);

const completeStudents = studentDetails.map(student => {
    const grade = studentGrades.find(
        item => item.id === student.id
    );

    return {
        ...student,
        ...grade
    };
});

console.log("\nComplete student details:");
console.log(completeStudents);

const passedStudents = completeStudents.filter(
    student => student.marks != null && student.marks >= 50
);

console.log("\nPassed students:");
console.log(passedStudents);

const studentNames = completeStudents.map(
    student => student.name
);

console.log("\nStudent names:");
console.log(studentNames);

const validGrades = completeStudents.filter(
    student => student.marks != null
);

const totalMarks = validGrades.reduce(
    (total, student) => total + student.marks,
    0
);

const averageMarks = validGrades.length > 0
    ? totalMarks / validGrades.length
    : 0;

console.log("\nTotal marks:", totalMarks);
console.log("Average marks:", averageMarks);

const passRate = validGrades.length > 0
    ? (passedStudents.length / validGrades.length) * 100
    : 0;

console.log("Pass rate:", passRate.toFixed(2) + "%");

const selectedStudent = completeStudents.find(
    student => student.name === "Priya"
);

console.log("\nSelected student:");
console.log(selectedStudent);

const rankedStudents = [...validGrades].sort(
    (a, b) => b.marks - a.marks
);

console.log("\nRanked students:");
console.log(rankedStudents);

const topStudent = rankedStudents[0];

console.log("Top student:", topStudent.name);
console.log("Top marks:", topStudent.marks);

const missingGradeStudent = completeStudents.find(
    student => student.name === "Rahul"
);

const obtainedMarks = missingGradeStudent?.marks;

console.log("\nRahul's marks:", obtainedMarks);

const finalMarks = missingGradeStudent?.marks ?? "Not Available";

console.log("Final marks:", finalMarks);