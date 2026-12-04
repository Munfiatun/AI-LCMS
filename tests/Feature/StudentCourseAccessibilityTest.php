<?php

namespace Tests\Feature;

use App\Models\Course;
use App\Models\CourseEnrollment;
use App\Models\Role;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class StudentCourseAccessibilityTest extends TestCase
{
    use RefreshDatabase;

    public function test_enrolled_course_progress_has_course_specific_accessible_name_and_value(): void
    {
        $teacher = User::factory()->create([
            'role_id' => Role::firstOrCreate(['name' => Role::ROLE_INSTRUCTOR], ['label' => 'Instructor'])->id,
            'is_active' => true,
        ]);
        $student = User::factory()->create([
            'role_id' => Role::firstOrCreate(['name' => Role::ROLE_STUDENT], ['label' => 'Student'])->id,
            'is_active' => true,
        ]);
        $course = Course::factory()->create([
            'instructor_id' => $teacher->id,
            'title' => 'Pemrograman Web',
            'status' => Course::STATUS_PUBLISHED,
            'published_at' => now(),
        ]);
        CourseEnrollment::create([
            'course_id' => $course->id,
            'student_id' => $student->id,
            'status' => 'active',
            'progress_percentage' => 42,
        ]);

        $this->actingAs($student)
            ->get(route('student.courses.index'))
            ->assertOk()
            ->assertSee('student-workspace')
            ->assertSee('role="progressbar" aria-label="Progres belajar kursus Pemrograman Web"', false)
            ->assertSee('aria-valuemin="0" aria-valuemax="100" aria-valuenow="42" aria-valuetext="42 persen selesai"', false)
            ->assertSee('42% Selesai');
    }

    public function test_course_progress_accessible_name_escapes_course_titles(): void
    {
        $teacher = User::factory()->create([
            'role_id' => Role::firstOrCreate(['name' => Role::ROLE_INSTRUCTOR], ['label' => 'Instructor'])->id,
            'is_active' => true,
        ]);
        $student = User::factory()->create([
            'role_id' => Role::firstOrCreate(['name' => Role::ROLE_STUDENT], ['label' => 'Student'])->id,
            'is_active' => true,
        ]);
        $course = Course::factory()->create([
            'instructor_id' => $teacher->id,
            'title' => 'HTML & CSS',
            'status' => Course::STATUS_PUBLISHED,
            'published_at' => now(),
        ]);
        CourseEnrollment::create([
            'course_id' => $course->id,
            'student_id' => $student->id,
            'status' => 'completed',
            'progress_percentage' => 100,
        ]);

        $this->actingAs($student)
            ->get(route('student.courses.index'))
            ->assertOk()
            ->assertSee('aria-label="Progres belajar kursus HTML &amp; CSS"', false)
            ->assertSee('aria-valuetext="100 persen selesai"', false);
    }
}
