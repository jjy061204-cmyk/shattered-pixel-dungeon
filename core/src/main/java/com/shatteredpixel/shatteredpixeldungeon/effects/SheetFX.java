/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 그림 표(FxSheet)의 이펙트 하나를 재생함 (12-26): 마도사 마법과 기사단장 검격이 함께 씀. 원작 도트와 같은 굵기(1배)이고,
 * 방향이 있는 그림은 돌리지 않고 가장 가까운 줄(0~90도)을 골라 뒤집음 (영혼의 마법궁과 같은 방식)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.glwrap.Blending;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

//new SheetFX( 그림 ).at( 자리 ).turn( 각도 )….show()
public class SheetFX extends Image {

	public final FxSheet sheet;
	protected float time = 0;
	private float wait = 0, pace = 1f;
	private int row = 0;              //방향 줄
	private boolean loop = false;
	private CharSprite on = null;     //따라다닐 이
	private float dx = 0, dy = 0;
	private Callback then = null;
	private float thenAt = 0;

	public SheetFX( FxSheet sheet ){
		super( sheet.file );
		this.sheet = sheet;
		set( 0 );
	}

	private int now = -1;

	//장이 바뀔 때만 (매 프레임 다시 올리면 그림이 많을 때 느려짐)
	private void set( int f ){
		int i = row * sheet.count + f, key = i * 4 + (flipHorizontal ? 2 : 0) + (flipVertical ? 1 : 0);
		if (key == now) return;
		now = key;
		frame( i % sheet.cols * sheet.w, i / sheet.cols * sheet.h, sheet.w, keep > 0 ? keep : sheet.h );
	}

	//위에서부터 rows줄만 보임 (바닥에 붙는 아랫부분을 뺄 때)
	private int keep = 0;
	public SheetFX top( int rows ){
		keep = rows;
		now = -1;
		set( 0 );
		return this;
	}

	//장을 바깥에서 고름 (저절로 넘어가지 않음). half: 반 바퀴 돌린 그림 (TwinDragons)
	private boolean still = false;
	public SheetFX pose( int f, boolean half ){
		still = true;
		flipHorizontal = flipVertical = half;
		set( f );
		return at( px, py );
	}

	private float px = 0, py = 0;

	public SheetFX at( float px, float py ){
		this.px = px;
		this.py = py;
		//뒤집힌 그림은 붙잡는 점도 뒤집힘
		x = px - (flipHorizontal ? sheet.w - sheet.ox : sheet.ox);
		y = py - (flipVertical ? sheet.h - sheet.oy : sheet.oy);
		return this;
	}

	public SheetFX at( PointF p ){ return at( p.x, p.y ); }

	//방향 (도, 오른쪽이 0이고 아래로 돎)
	public SheetFX turn( float degrees ){ return turn( degrees, false ); }

	//up: 참이면 뒤집힌 줄을 써서 반대쪽으로 휘두름 (휘두르는 쪽이 따로 있는 그림만)
	public SheetFX turn( float degrees, boolean up ){
		if (sheet.dirs <= 1) return this;
		float a = ((degrees % 360) + 360) % 360;
		boolean fx = a > 90 && a < 270, fy = a > 180;
		if (fx && fy) a -= 180;
		else if (fx) a = 180 - a;
		else if (fy) a = 360 - a;
		row = Math.round( a / 90f * (sheet.dirs - 1) );
		//한쪽만 뒤집으면 휘두르는 쪽도 뒤집히므로 반대 줄을 고름
		if (sheet.mirror && (up ^ (fx ^ fy))) row += sheet.dirs;
		flipHorizontal = fx;
		flipVertical = fy;
		set( 0 );
		return at( px, py );
	}

	//방향이 없는 그림을 좌우로 뒤집음
	public SheetFX flip( boolean on ){
		flipHorizontal = on;
		set( 0 );
		return at( px, py );
	}

	//마지막 장에서 멈춰 있음 (seconds가 지나면 사라짐)
	private float hold = 0;
	public SheetFX hold( float seconds ){ hold = seconds; return this; }

	public SheetFX delay( float seconds ){ wait = seconds; return this; }
	public SheetFX pace( float k ){ pace = k; return this; }
	//흰 그림(오러)을 물들임
	public SheetFX tone( int color ){ hardlight( color ); return this; }
	public SheetFX fade( float a ){ alpha( a ); return this; }
	public SheetFX loop(){ loop = true; return this; }

	//움직이는 이를 따라다님
	public SheetFX on( CharSprite sprite, float ox, float oy ){
		on = sprite;
		dx = ox;
		dy = oy;
		PointF c = sprite.center();
		return at( c.x + ox, c.y + oy );
	}

	//seconds 뒤에 한 번 부름 (그림이 닿는 순간)
	public SheetFX then( float seconds, Callback call ){
		thenAt = seconds;
		then = call;
		return this;
	}

	public SheetFX show(){
		visible = wait <= 0;
		GameScene.effect( this );
		return this;
	}

	//캐릭터 아래, 바닥에
	public SheetFX lay(){
		visible = wait <= 0;
		GameScene.floorEffect( this );
		return this;
	}

	@Override
	public void update(){
		super.update();
		if (on != null){
			if (on.parent == null || !on.exists){
				fire();
				killAndErase();
				return;
			}
			PointF c = on.center();
			at( c.x + dx, c.y + dy );
		}
		if (still) return;
		time += Game.elapsed;
		if (then != null && time >= thenAt) fire();
		float t = (time - wait) * pace;
		visible = t >= 0 && (on == null || on.visible);
		if (t < 0) return;
		int f = (int) (t / sheet.dur);
		if (f < sheet.count) set( f );
		else if (loop) set( f % sheet.count );
		else if (t < sheet.count * sheet.dur + hold) set( sheet.count - 1 );
		else {
			visible = false;
			if (then == null) killAndErase();
		}
	}

	private void fire(){
		if (then == null) return;
		Callback c = then;
		then = null;
		c.call();
	}

	//옅게 한 번 덮고, 그 위에 빛 섞기로 옅게 한 번 더
	@Override
	public void draw(){
		super.draw();
		if (sheet.light <= 0) return;
		float a = am, b = aa;
		am = a * sheet.light;
		aa = b * sheet.light;
		Blending.setLightMode();
		super.draw();
		Blending.setNormalMode();
		am = a;
		aa = b;
	}

	public static float angle( PointF a, PointF b ){
		return (float) Math.toDegrees( Math.atan2( b.y - a.y, b.x - a.x ) );
	}
}
